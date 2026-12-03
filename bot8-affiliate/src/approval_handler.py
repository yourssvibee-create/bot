"""Bot 8 handler for the shared Telegram approval poll.

Registered callbacks (b8:*) — see notify.py for the sender side.
"""
from __future__ import annotations

import sys
from datetime import datetime, timezone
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

from src import config as _cfg  # fires require_bot_id({"bot8"})
from src.outreach import dispatcher as _dispatch
from src.onboard import stripe_connect as _connect
from src.onboard import code_minter as _mint
from src.onboard import welcome_kit as _kit
from src.pay import payout_runner as _runner

log = get_logger("bot8.approval")


# ─── DM approvals ────────────────────────────────────────────────────────
def _on_dm_approve(cq: dict[str, Any]) -> None:
    oid = cq["data"].split(":", 2)[2]
    row = fetch_one("SELECT * FROM bot8_outreach WHERE id = %s", (oid,))
    if not row:
        send_message(f"[BOT8] outreach {oid} not found")
        return
    execute(
        "UPDATE bot8_outreach SET approved_at = NOW() WHERE id = %s AND approved_at IS NULL",
        (oid,),
    )
    try:
        _dispatch.dispatch_single(oid)
    except Exception as e:  # noqa: BLE001
        log.exception("dispatch failed for %s", oid)
        send_message(f"[BOT8] ❌ dispatch failed {oid}: {e}")
        return
    send_message(f"[BOT8] ✅ DM sent (outreach {str(oid)[:8]})")


def _on_dm_reject(cq: dict[str, Any]) -> None:
    oid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot8_outreach SET rejected_at = NOW(), reply_classification = 'skipped' "
        "WHERE id = %s",
        (oid,),
    )
    send_message(f"[BOT8] ⏭ skipped {str(oid)[:8]}")


# ─── Onboarding approvals ────────────────────────────────────────────────
def _on_onboard_approve(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    prospect = fetch_one("SELECT * FROM bot8_prospects WHERE id = %s", (pid,))
    if not prospect:
        send_message(f"[BOT8] prospect {pid} not found")
        return
    code = _mint.mint_code(prospect["handle"])
    affiliate_id = _connect.create_affiliate(prospect_id=pid, tracking_code=code)
    try:
        link = _connect.onboarding_link(affiliate_id)
    except Exception as e:  # noqa: BLE001
        send_message(f"[BOT8] ❌ Stripe Connect onboard-link failed: {e}")
        return
    _kit.send_welcome(affiliate_id=affiliate_id, prospect=dict(prospect), onboarding_link=link, code=code)
    send_message(f"[BOT8] 🎉 onboarded @{prospect['handle']} · code <code>{code}</code>")


def _on_onboard_reject(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    execute(
        "INSERT INTO bot8_rejected(prospect_id, reason) VALUES (%s, %s)",
        (pid, "telegram-rejected-at-onboarding"),
    )
    execute("UPDATE bot8_prospects SET status = 'rejected' WHERE id = %s", (pid,))
    send_message(f"[BOT8] ❌ onboarding rejected for prospect {pid[:8]}")


# ─── Payout batch approvals ──────────────────────────────────────────────
def _on_payout_approve(cq: dict[str, Any]) -> None:
    batch_id = cq["data"].split(":", 2)[2]
    if not _cfg.payout_live():
        send_message("[BOT8] ⛔ BOT8_PAYOUT_LIVE=false — set env true then re-approve")
        return
    execute(
        "UPDATE bot8_payouts SET approved_at = NOW(), status = 'approved' "
        "WHERE batch_id = %s AND status = 'pending'",
        (batch_id,),
    )
    try:
        summary = _runner.run_batch(batch_id)
    except Exception as e:  # noqa: BLE001
        log.exception("payout batch %s failed", batch_id)
        send_message(f"[BOT8] ❌ payout batch failed: {e}")
        return
    send_message(
        f"[BOT8] 💸 payout complete · {summary['paid']} paid · "
        f"{summary['failed']} failed · ${summary['total']:,.2f}"
    )


def _on_payout_reject(cq: dict[str, Any]) -> None:
    batch_id = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot8_payouts SET status = 'held' WHERE batch_id = %s AND status = 'pending'",
        (batch_id,),
    )
    send_message(f"[BOT8] ⏸ payout batch {batch_id[:8]} held")


# ─── Morning digest provider ─────────────────────────────────────────────
def _pending_items() -> list[PendingItem]:
    """Items waiting on a Telegram tap: unsent DM drafts + pending payout batches."""
    items: list[PendingItem] = []

    dms = fetch_all(
        """
        SELECT o.id, o.touch_number, p.platform, p.handle, p.follower_count, p.score
        FROM bot8_outreach o
        JOIN bot8_prospects p ON p.id = o.prospect_id
        WHERE o.approved_at IS NULL
          AND o.rejected_at IS NULL
          AND o.sent_at IS NULL
        ORDER BY p.score DESC NULLS LAST, o.drafted_at DESC
        LIMIT 20
        """
    )
    for r in dms:
        items.append(
            PendingItem(
                bot="bot8",
                item_id=str(r["id"]),
                title=f"DM t{r['touch_number']} · {r['platform']} @{r['handle']}",
                subtitle=f"{int(r.get('follower_count') or 0):,} followers · score {int(r.get('score') or 0)}",
                approve_cb=f"b8:ap:{r['id']}",
                reject_cb=f"b8:ar:{r['id']}",
            )
        )

    batches = fetch_all(
        """
        SELECT batch_id, SUM(total_commission) AS total, COUNT(*) AS n,
               MIN(period_start) AS period_start
        FROM bot8_payouts
        WHERE status = 'pending'
        GROUP BY batch_id
        """
    )
    for b in batches:
        items.append(
            PendingItem(
                bot="bot8",
                item_id=str(b["batch_id"]),
                title=f"Payout batch · {b['period_start']:%Y-%m}",
                subtitle=f"${float(b['total']):,.2f} · {int(b['n'])} affiliates",
                approve_cb=f"b8:pa:{b['batch_id']}",
                reject_cb=f"b8:pr:{b['batch_id']}",
            )
        )
    return items


# ─── Registration ────────────────────────────────────────────────────────
def register() -> None:
    register_callback("b8:ap", _on_dm_approve)
    register_callback("b8:ar", _on_dm_reject)
    register_callback("b8:op", _on_onboard_approve)
    register_callback("b8:or", _on_onboard_reject)
    register_callback("b8:pa", _on_payout_approve)
    register_callback("b8:pr", _on_payout_reject)
    register_pending_provider(_pending_items)
    log.info("bot8 callbacks registered")


# Auto-register on import so the shared poll picks them up.
register()
