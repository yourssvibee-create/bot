"""Bot 3 handler for the shared Telegram approval poll.

Callback contract (prefix 'b3:'):
  b3:oa:<opportunity_id>   approve opportunity → generation queue
  b3:or:<opportunity_id>   reject opportunity
  b3:pa:<product_id>       approve product → publish to 3 marketplaces
  b3:pr:<product_id>       reject product
  b3:fa:<alert_id>         approve F5Bot auto-reply
  b3:fr:<alert_id>         skip F5Bot alert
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

from src import config as _cfg  # fires require_bot_id({"bot3"})

log = get_logger("bot3.approval")


def _on_opp_approve(cq: dict[str, Any]) -> None:
    opp_id = cq["data"].split(":", 2)[2]
    execute("UPDATE bot3_opportunities SET status = 'picked' WHERE id = %s", (opp_id,))
    send_message(f"[BOT3] opportunity picked: {opp_id} — generating on next run")


def _on_opp_reject(cq: dict[str, Any]) -> None:
    opp_id = cq["data"].split(":", 2)[2]
    execute("UPDATE bot3_opportunities SET status = 'rejected' WHERE id = %s", (opp_id,))
    execute(
        "INSERT INTO bot3_rejected (opportunity_id, reason) VALUES (%s, 'manual_reject')",
        (opp_id,),
    )
    send_message(f"[BOT3] rejected: {opp_id}")


def _on_product_approve(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    row = fetch_one("SELECT status FROM bot3_products WHERE id = %s", (pid,))
    if not row:
        send_message(f"[BOT3] product {pid} not found")
        return
    execute(
        "UPDATE bot3_products SET status = 'approved' WHERE id = %s AND status = 'draft'",
        (pid,),
    )
    if not _cfg.listing_live_enabled():
        send_message(f"[BOT3] approved product {pid} (LISTING_LIVE=false — dry run only)")
        return
    # Live publish handoff.
    from src.orchestrator import cmd_publish_one

    try:
        cmd_publish_one(pid)
        send_message(f"[BOT3] published product {pid} across 3 marketplaces")
    except Exception as e:  # noqa: BLE001
        execute(
            "UPDATE bot3_products SET status = 'draft' WHERE id = %s",
            (pid,),
        )
        send_message(f"[BOT3] publish FAILED {pid}: {e}")


def _on_product_reject(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot3_products SET status = 'killed' WHERE id = %s", (pid,))
    send_message(f"[BOT3] killed product {pid}")


def _on_f5bot_approve(cq: dict[str, Any]) -> None:
    aid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot3_f5bot_alerts SET status = 'approved' WHERE id = %s", (aid,))
    send_message(f"[BOT3] f5bot reply queued: {aid}")


def _on_f5bot_skip(cq: dict[str, Any]) -> None:
    aid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot3_f5bot_alerts SET status = 'rejected' WHERE id = %s", (aid,))
    send_message(f"[BOT3] f5bot alert skipped: {aid}")


register_callback("b3:oa:", _on_opp_approve)
register_callback("b3:or:", _on_opp_reject)
register_callback("b3:pa:", _on_product_approve)
register_callback("b3:pr:", _on_product_reject)
register_callback("b3:fa:", _on_f5bot_approve)
register_callback("b3:fr:", _on_f5bot_skip)


def _pending_items() -> list[PendingItem]:
    out: list[PendingItem] = []
    try:
        for r in fetch_all(
            "SELECT id, title FROM bot3_opportunities "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot3", item_id=str(r["id"]),
                title=f"Opp: {(r.get('title') or '')[:50]}",
                subtitle="opportunity pending approval",
                approve_cb=f"b3:oa:{r['id']}", reject_cb=f"b3:or:{r['id']}",
            ))
    except Exception:
        pass
    try:
        for r in fetch_all(
            "SELECT id, title FROM bot3_products "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot3", item_id=str(r["id"]),
                title=f"Product: {(r.get('title') or '')[:50]}",
                subtitle="product pending approval",
                approve_cb=f"b3:pa:{r['id']}", reject_cb=f"b3:pr:{r['id']}",
            ))
    except Exception:
        pass
    return out


register_pending_provider(_pending_items)
