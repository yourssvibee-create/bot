"""Bot 18 handler for the shared Telegram approval poll."""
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

from src import config as _cfg  # fires require_bot_id({"bot14"})

log = get_logger("bot14.approval")


def _on_approve(cq: dict[str, Any]) -> None:
    mid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot14_maps SET status = 'approved', approved_at = NOW() "
        "WHERE id = %s AND status = 'generated'",
        (mid,),
    )
    send_message(f"[BOT14] ✅ queued upload for {mid[:8]}")


def _on_reject(cq: dict[str, Any]) -> None:
    mid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot14_maps SET status = 'rejected' WHERE id = %s AND status = 'generated'",
        (mid,),
    )
    send_message(f"[BOT14] ❌ rejected {mid[:8]}")


def _on_kill(cq: dict[str, Any]) -> None:
    mid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot14_maps SET status = 'failed' WHERE id = %s", (mid,))
    send_message(f"[BOT14] 🪦 killed map {mid[:8]}")


def _pending_items() -> list[PendingItem]:
    rows = fetch_all(
        """
        SELECT id, title, race_type, region, vehicle_class
        FROM bot14_maps WHERE status = 'generated'
        ORDER BY generated_at DESC LIMIT 10
        """
    )
    out: list[PendingItem] = []
    for r in rows:
        out.append(
            PendingItem(
                bot="bot14",
                item_id=str(r["id"]),
                title=f"GTA: {(r.get('title') or '')[:50]}",
                subtitle=f"{r.get('race_type')} · {r.get('region')} · {r.get('vehicle_class')}",
                approve_cb=f"b18:ap:{r['id']}",
                reject_cb=f"b18:rj:{r['id']}",
            )
        )
    return out


def register() -> None:
    register_callback("b18:ap", _on_approve)
    register_callback("b18:rj", _on_reject)
    register_callback("b18:ki", _on_kill)
    register_pending_provider(_pending_items)
    log.info("bot14 callbacks registered")


register()
