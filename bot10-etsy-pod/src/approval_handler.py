"""Bot 13 handler for shared Telegram approval poll.

Callback contract:
  b13:da:<design_id>    approve design → create listing (gate: BOT10_LISTING_LIVE)
  b13:dr:<design_id>    reject design
  b13:de:<design_id>    edit prompt (requests re-generate)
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
from shared.telegram import answer_callback_query, send_message

from src import config as _cfg  # fires require_bot_id({"bot10"})
from src.etsy import publisher as _publisher

log = get_logger("bot10.approval")


def _on_design_approve(cq: dict[str, Any]) -> None:
    design_id = cq["data"].split(":", 2)[2]
    row = fetch_one("select id, status from bot10_designs where id = %s", (design_id,))
    if not row:
        answer_callback_query(cq["id"], "unknown design")
        return
    execute(
        "update bot10_designs set status = 'approved', approved_at = now() where id = %s",
        (design_id,),
    )
    try:
        listing_id = _publisher.publish_approved_design(design_id)
        answer_callback_query(cq["id"], f"listed: {listing_id}")
    except PermissionError as e:
        answer_callback_query(cq["id"], str(e))
        send_message(f"<b>Bot 13 publish blocked</b>\n{e}")
    except Exception as e:
        log.exception("publish failed: %s", e)
        answer_callback_query(cq["id"], "publish failed")
        send_message(f"<b>Bot 13 publish error</b>\n<code>{design_id}</code>: {e}")


def _on_design_reject(cq: dict[str, Any]) -> None:
    design_id = cq["data"].split(":", 2)[2]
    execute(
        "update bot10_designs set status = 'rejected', "
        "rejection_reason = 'human_telegram' where id = %s",
        (design_id,),
    )
    execute(
        "insert into bot10_rejected (design_id, reason) values (%s, 'human_rejected')",
        (design_id,),
    )
    answer_callback_query(cq["id"], "rejected")


def _on_design_edit(cq: dict[str, Any]) -> None:
    design_id = cq["data"].split(":", 2)[2]
    execute(
        "update bot10_designs set status = 'draft', "
        "rejection_reason = 'edit_requested' where id = %s",
        (design_id,),
    )
    answer_callback_query(cq["id"], "requeued for regeneration")


register_callback("b13:da:", _on_design_approve)
register_callback("b13:dr:", _on_design_reject)
register_callback("b13:de:", _on_design_edit)


def _pending_items() -> list[PendingItem]:
    out: list[PendingItem] = []
    try:
        for r in fetch_all(
            "SELECT id, niche_slug, prompt FROM bot10_designs "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 10"
        ):
            out.append(PendingItem(
                bot="bot10", item_id=str(r["id"]),
                title=f"Design ({r.get('niche_slug') or '?'})",
                subtitle=(r.get('prompt') or '')[:60],
                approve_cb=f"b13:da:{r['id']}",
                reject_cb=f"b13:dr:{r['id']}",
                edit_cb=f"b13:de:{r['id']}",
            ))
    except Exception:
        pass
    return out


register_pending_provider(_pending_items)
