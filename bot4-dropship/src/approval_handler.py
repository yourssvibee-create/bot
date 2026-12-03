"""Bot 4 handler for the shared Telegram approval poll.

Callback contract (prefix 'b4:'):
  b4:pa:<opportunity_id>   approve product candidate -> list
  b4:pr:<opportunity_id>   reject product candidate
  b4:oa:<order_id>         approve order dispatch
  b4:or:<order_id>         hold order (manual review)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from shared.approval_poll_core import register_callback
from shared.db import execute, fetch_all, fetch_one
from shared.digest_registry import PendingItem, register_pending_provider
from shared.logging import get_logger
from shared.telegram import send_message

from src import config as _cfg  # fires require_bot_id({"bot4"})

log = get_logger("bot4.approval")


def _on_product_approve(cq: dict[str, Any]) -> None:
    opp_id = cq["data"].split(":", 2)[2]
    execute("UPDATE bot4_opportunities SET status = 'approved' WHERE id = %s", (opp_id,))
    send_message(f"[BOT4] product candidate approved: {opp_id} — listing on next run")


def _on_product_reject(cq: dict[str, Any]) -> None:
    opp_id = cq["data"].split(":", 2)[2]
    execute("UPDATE bot4_opportunities SET status = 'rejected' WHERE id = %s", (opp_id,))
    execute(
        "INSERT INTO bot4_rejected (opportunity_id, reason) VALUES (%s, 'manual_telegram_reject')",
        (opp_id,),
    )
    send_message(f"[BOT4] rejected: {opp_id}")


def _on_order_approve(cq: dict[str, Any]) -> None:
    order_id = cq["data"].split(":", 2)[2]
    row = fetch_one("SELECT status FROM bot4_orders WHERE id = %s", (order_id,))
    if not row:
        send_message(f"[BOT4] order {order_id} not found")
        return
    if not _cfg.auto_dispatch_enabled():
        execute(
            "UPDATE bot4_orders SET status = 'approved', approved_at = NOW() WHERE id = %s",
            (order_id,),
        )
        send_message(f"[BOT4] approved order {order_id} (AUTO_DISPATCH=false — manual dispatch required)")
        return
    from src.orders.dispatch import dispatch_order

    try:
        dispatch_order(order_id)
        send_message(f"[BOT4] dispatched order {order_id}")
    except Exception as e:  # noqa: BLE001
        send_message(f"[BOT4] dispatch FAILED {order_id}: {e}")


def _on_order_hold(cq: dict[str, Any]) -> None:
    order_id = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot4_orders SET status = 'disputed', failure_reason = 'manual hold' WHERE id = %s",
        (order_id,),
    )
    send_message(f"[BOT4] held order {order_id} for manual review")


register_callback("b4:pa:", _on_product_approve)
register_callback("b4:pr:", _on_product_reject)
register_callback("b4:oa:", _on_order_approve)
register_callback("b4:or:", _on_order_hold)


def _pending_items() -> list[PendingItem]:
    out: list[PendingItem] = []
    try:
        for r in fetch_all(
            "SELECT id, title FROM bot4_products "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot4", item_id=str(r["id"]),
                title=f"Product: {(r.get('title') or '')[:50]}",
                subtitle="dropship product pending",
                approve_cb=f"b4:pa:{r['id']}", reject_cb=f"b4:pr:{r['id']}",
            ))
    except Exception:
        pass
    try:
        for r in fetch_all(
            "SELECT id, customer_name FROM bot4_orders "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot4", item_id=str(r["id"]),
                title=f"Order: {str(r.get('customer_name') or '')[:50]}",
                subtitle="order awaiting approval",
                approve_cb=f"b4:oa:{r['id']}", reject_cb=f"b4:or:{r['id']}",
            ))
    except Exception:
        pass
    return out


register_pending_provider(_pending_items)
