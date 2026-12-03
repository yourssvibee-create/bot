"""Bot 16 handler for the shared Telegram approval poll."""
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

from src import config as _cfg  # fires require_bot_id({"bot16"})

log = get_logger("bot16.approval")


def _on_video_approve(cq: dict[str, Any]) -> None:
    vid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot16_videos SET status = 'approved', approved_at = NOW() "
        "WHERE id = %s AND status = 'pending'",
        (vid,),
    )
    send_message(f"[BOT16] ✅ approved video {vid[:8]}")


def _on_video_reject(cq: dict[str, Any]) -> None:
    vid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot16_videos SET status = 'failed' WHERE id = %s AND status = 'pending'",
        (vid,),
    )
    send_message(f"[BOT16] ❌ rejected video {vid[:8]}")


def _on_product_approve_all(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    n = execute(
        "UPDATE bot16_videos SET status = 'approved', approved_at = NOW() "
        "WHERE product_id = %s AND status = 'pending'",
        (pid,),
    )
    send_message(f"[BOT16] ✅ approved all videos for product {pid[:8]} (n={int(n or 0)})")


def _on_product_reject_all(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot16_videos SET status = 'failed' WHERE product_id = %s AND status = 'pending'",
        (pid,),
    )
    send_message(f"[BOT16] ❌ rejected all videos for product {pid[:8]}")


def _on_kill(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot16_products SET status = 'killed', killed_at = NOW() WHERE id = %s", (pid,))
    execute(
        "UPDATE bot16_videos SET status = 'failed' WHERE product_id = %s AND status = 'pending'",
        (pid,),
    )
    send_message(f"[BOT16] 🪦 killed product {pid[:8]}")


def _pending_items() -> list[PendingItem]:
    rows = fetch_all(
        """
        SELECT p.id, p.title, p.commission_pct, p.price, COUNT(v.id) AS n_videos
        FROM bot16_products p
        JOIN bot16_videos v ON v.product_id = p.id
        WHERE p.status = 'generating' AND v.status = 'pending'
        GROUP BY p.id, p.title, p.commission_pct, p.price
        ORDER BY p.selected_at DESC
        LIMIT 10
        """
    )
    out: list[PendingItem] = []
    for r in rows:
        out.append(
            PendingItem(
                bot="bot16",
                item_id=str(r["id"]),
                title=f"TTS: {(r.get('title') or '')[:50]}",
                subtitle=f"${float(r.get('price') or 0):.2f} × {float(r.get('commission_pct') or 0):.0%} · "
                         f"{int(r.get('n_videos') or 0)} videos pending",
                approve_cb=f"b16:aa:{r['id']}",
                reject_cb=f"b16:ar:{r['id']}",
            )
        )
    return out


def register() -> None:
    register_callback("b16:pa", _on_video_approve)
    register_callback("b16:pr", _on_video_reject)
    register_callback("b16:aa", _on_product_approve_all)
    register_callback("b16:ar", _on_product_reject_all)
    register_callback("b16:ka", _on_kill)
    register_pending_provider(_pending_items)
    log.info("bot16 callbacks registered")


register()
