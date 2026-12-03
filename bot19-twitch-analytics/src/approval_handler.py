"""Bot 19 handler for the shared Telegram approval poll."""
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

from src import config as _cfg  # fires require_bot_id({"bot19"})

log = get_logger("bot19.approval")


def _on_approve(cq: dict[str, Any]) -> None:
    rid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot19_reports SET status = 'approved', approved_at = NOW() "
        "WHERE id = %s AND status = 'pending'",
        (rid,),
    )
    send_message(f"[BOT19] ✅ pitch queued {rid[:8]}")


def _on_reject(cq: dict[str, Any]) -> None:
    rid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot19_reports SET status = 'rejected' WHERE id = %s AND status = 'pending'",
        (rid,),
    )
    send_message(f"[BOT19] ❌ rejected pitch {rid[:8]}")


def _on_kill(cq: dict[str, Any]) -> None:
    sid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot19_streamers SET status = 'opted_out' WHERE id = %s", (sid,))
    execute(
        "UPDATE bot19_reports SET status = 'rejected' WHERE streamer_id = %s AND status = 'pending'",
        (sid,),
    )
    send_message(f"[BOT19] 🪦 opted-out streamer {sid[:8]}")


def _pending_items() -> list[PendingItem]:
    rows = fetch_all(
        """
        SELECT r.id, s.display_name, s.follower_count, s.avg_viewers_30d
        FROM bot19_reports r
        JOIN bot19_streamers s ON s.id = r.streamer_id
        WHERE r.status = 'pending'
        ORDER BY r.built_at DESC
        LIMIT 10
        """
    )
    out: list[PendingItem] = []
    for r in rows:
        out.append(
            PendingItem(
                bot="bot19",
                item_id=str(r["id"]),
                title=f"TW: {(r.get('display_name') or '')[:50]}",
                subtitle=f"{int(r.get('follower_count') or 0):,} followers · "
                         f"{float(r.get('avg_viewers_30d') or 0):,.0f} avg viewers",
                approve_cb=f"b19:ap:{r['id']}",
                reject_cb=f"b19:rj:{r['id']}",
            )
        )
    return out


def register() -> None:
    register_callback("b19:ap", _on_approve)
    register_callback("b19:rj", _on_reject)
    register_callback("b19:ki", _on_kill)
    register_pending_provider(_pending_items)
    log.info("bot19 callbacks registered")


register()
