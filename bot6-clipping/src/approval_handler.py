"""Bot 6 shim — register the existing approval poller's callback handler
against the shared Telegram approval poll so bot6 joins the universal
`b6:*` callback routing instead of running its own getUpdates loop.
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
from shared.db import fetch_all
from shared.digest_registry import PendingItem, register_pending_provider
from shared.logging import get_logger
from shared.telegram import answer_callback_query, send_message

from src import config as _cfg  # noqa: F401 — fires require_bot_id({"bot6"})
from src.approval.poller import handle_callback as _handle

log = get_logger("bot6.approval")


def _on_callback(cq: dict[str, Any]) -> None:
    ack = _handle(cq)
    try:
        answer_callback_query(cq["id"], text=ack[:200])
    except Exception:  # noqa: BLE001
        pass
    send_message(f"[BOT6] {ack}")


def _pending_items() -> list[PendingItem]:
    rows = fetch_all(
        """
        SELECT id, title, hook_variants
        FROM bot6_clips
        WHERE status = 'pending' AND approved_at IS NULL
        ORDER BY created_at DESC
        LIMIT 10
        """
    )
    out: list[PendingItem] = []
    for r in rows:
        out.append(
            PendingItem(
                bot="bot6",
                item_id=str(r["id"]),
                title=f"Clip: {(r.get('title') or '')[:50]}",
                subtitle="3 hooks pending — pick A/B/C",
                approve_cb=f"b6:approve:{r['id']}:a",
                reject_cb=f"b6:reject:{r['id']}",
            )
        )
    return out


def register() -> None:
    register_callback("b6:", _on_callback)
    register_pending_provider(_pending_items)
    log.info("bot6 callbacks registered")


register()
