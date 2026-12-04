"""Bot 20 handler for the shared Telegram approval poll.

Batch id = first track's generated_at::date::text (packed in callback as batch_id).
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
from shared.db import execute, fetch_all
from shared.digest_registry import PendingItem, register_pending_provider
from shared.logging import get_logger
from shared.telegram import send_message

from src import config as _cfg  # fires require_bot_id({"bot16"})

log = get_logger("bot16.approval")


def _on_track_approve(cq: dict[str, Any]) -> None:
    tid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot16_tracks SET status = 'approved', approved_at = NOW() "
        "WHERE id = %s AND status = 'pending'",
        (tid,),
    )
    send_message(f"[BOT16] ✅ approved track {tid[:8]}")


def _on_track_reject(cq: dict[str, Any]) -> None:
    tid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot16_tracks SET status = 'rejected' WHERE id = %s AND status = 'pending'",
        (tid,),
    )
    send_message(f"[BOT16] ❌ rejected track {tid[:8]}")


def _on_batch_approve(cq: dict[str, Any]) -> None:
    batch = cq["data"].split(":", 2)[2]
    n = execute(
        "UPDATE bot16_tracks SET status = 'approved', approved_at = NOW() "
        "WHERE DATE(generated_at) = %s::date AND status = 'pending'",
        (batch,),
    )
    send_message(f"[BOT16] ✅ approved batch {batch} (n={int(n or 0)})")


def _on_batch_reject(cq: dict[str, Any]) -> None:
    batch = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot16_tracks SET status = 'rejected' WHERE DATE(generated_at) = %s::date AND status = 'pending'",
        (batch,),
    )
    send_message(f"[BOT16] ❌ rejected batch {batch}")


def _pending_items() -> list[PendingItem]:
    rows = fetch_all(
        """
        SELECT DATE(generated_at)::text AS batch, COUNT(*) AS n
        FROM bot16_tracks WHERE status = 'pending'
        GROUP BY batch ORDER BY batch DESC LIMIT 5
        """
    )
    out: list[PendingItem] = []
    for r in rows:
        batch = r["batch"]
        out.append(
            PendingItem(
                bot="bot16",
                item_id=batch,
                title=f"Audio batch {batch}",
                subtitle=f"{int(r.get('n') or 0)} tracks pending QA",
                approve_cb=f"b20:aa:{batch}",
                reject_cb=f"b20:ar:{batch}",
            )
        )
    return out


def register() -> None:
    register_callback("b20:ap", _on_track_approve)
    register_callback("b20:rj", _on_track_reject)
    register_callback("b20:aa", _on_batch_approve)
    register_callback("b20:ar", _on_batch_reject)
    register_pending_provider(_pending_items)
    log.info("bot16 callbacks registered")


register()
