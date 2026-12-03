"""Bot 5 handler for the shared Telegram approval poll.

Callback contract (prefix 'b5:'):
  b5:ua:<upload_id>     approve upload (requires BOT5_POSTING_LIVE=true to actually ship)
  b5:ur:<upload_id>     reject upload, mark failed
  b5:ta:<topic_id>      approve topic -> move status to 'picked'
  b5:tr:<topic_id>      reject topic -> status 'rejected'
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

from src import config as _cfg  # fires require_bot_id({"bot5"})

log = get_logger("bot5.approval")


def _on_upload_approve(cq: dict[str, Any]) -> None:
    upload_id = cq["data"].split(":", 2)[2]
    row = fetch_one("SELECT status FROM bot5_uploads WHERE id = %s", (upload_id,))
    if not row:
        send_message(f"[BOT5] upload {upload_id} not found")
        return
    if not _cfg.posting_live_enabled():
        execute(
            "UPDATE bot5_uploads SET status = 'approved' WHERE id = %s AND status = 'awaiting_approval'",
            (upload_id,),
        )
        send_message(f"[BOT5] approved {upload_id} (DRY — POSTING_LIVE=false)")
        return
    # Posting is live; hand off to publisher.
    from src.publish import yt_upload

    try:
        yt_upload.publish_by_upload_id(upload_id)
        send_message(f"[BOT5] uploaded {upload_id}")
    except Exception as e:  # noqa: BLE001
        execute(
            "UPDATE bot5_uploads SET status = 'failed', failure_reason = %s WHERE id = %s",
            (str(e)[:500], upload_id),
        )
        send_message(f"[BOT5] upload FAILED {upload_id}: {e}")


def _on_upload_reject(cq: dict[str, Any]) -> None:
    upload_id = cq["data"].split(":", 2)[2]
    execute("UPDATE bot5_uploads SET status = 'rejected' WHERE id = %s", (upload_id,))
    send_message(f"[BOT5] rejected upload {upload_id}")


def _on_topic_approve(cq: dict[str, Any]) -> None:
    tid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot5_topics SET status = 'picked' WHERE id = %s", (tid,))
    send_message(f"[BOT5] topic picked: {tid}")


def _on_topic_reject(cq: dict[str, Any]) -> None:
    tid = cq["data"].split(":", 2)[2]
    execute("UPDATE bot5_topics SET status = 'rejected' WHERE id = %s", (tid,))
    send_message(f"[BOT5] topic rejected: {tid}")


register_callback("b5:ua:", _on_upload_approve)
register_callback("b5:ur:", _on_upload_reject)
register_callback("b5:ta:", _on_topic_approve)
register_callback("b5:tr:", _on_topic_reject)


def _pending_items() -> list[PendingItem]:
    out: list[PendingItem] = []
    try:
        for r in fetch_all(
            "SELECT id, title FROM bot5_topics "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot5", item_id=str(r["id"]),
                title=f"Topic: {(r.get('title') or '')[:50]}",
                subtitle="video topic pending",
                approve_cb=f"b5:ta:{r['id']}", reject_cb=f"b5:tr:{r['id']}",
            ))
    except Exception:
        pass
    try:
        for r in fetch_all(
            "SELECT id, title FROM bot5_uploads "
            "WHERE status = 'pending' ORDER BY rendered_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot5", item_id=str(r["id"]),
                title=f"Upload: {(r.get('title') or '')[:50]}",
                subtitle="rendered video pending",
                approve_cb=f"b5:ua:{r['id']}", reject_cb=f"b5:ur:{r['id']}",
            ))
    except Exception:
        pass
    return out


register_pending_provider(_pending_items)
