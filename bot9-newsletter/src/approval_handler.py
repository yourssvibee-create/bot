"""Bot 9 handler for the shared Telegram approval poll.

Callback contract:
  b9:t:<topic_id>     approve/reject topic candidate  (payload uses approve:/reject: outer)
  b9:n:<edition_id>   approve/reject newsletter draft

Shared poller wraps the data as `approve:b9:t:123` / `reject:b9:t:123`.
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

from src import config as _cfg  # fires require_bot_id({"bot9"})

log = get_logger("bot9.approval")


# ─── Topic approval ──────────────────────────────────────────────────────
def _on_topic(cq: dict[str, Any]) -> None:
    data = cq["data"]
    verb, _b9, _t, tid = data.split(":", 3)
    tid = int(tid)
    if verb == "approve":
        execute(
            "UPDATE bot9_topics SET status='approved' WHERE id=%s AND status='queued'",
            (tid,),
        )
        send_message(f"[BOT9] topic {tid} approved")
    else:
        execute(
            "UPDATE bot9_topics SET status='rejected', rejected_reason='human_tap' WHERE id=%s",
            (tid,),
        )
        execute(
            "INSERT INTO bot9_rejected (ref_kind, ref_id, reason) VALUES ('topic', %s, 'human_tap')",
            (tid,),
        )
        send_message(f"[BOT9] topic {tid} rejected")


# ─── Newsletter draft approval ───────────────────────────────────────────
def _on_edition(cq: dict[str, Any]) -> None:
    data = cq["data"]
    verb, _b9, _n, eid = data.split(":", 3)
    eid = int(eid)
    user = cq.get("from", {}).get("username") or str(cq.get("from", {}).get("id", "?"))

    if verb == "approve":
        execute(
            """
            UPDATE bot9_editions
               SET status='approved',
                   approved_at=now(),
                   approved_by=%s,
                   publish_live=%s
             WHERE id=%s AND status IN ('draft','awaiting_tap')
            """,
            (user, _cfg.publish_live(), eid),
        )
        send_message(
            f"[BOT9] edition {eid} approved by @{user} "
            f"(publish_live={_cfg.publish_live()})"
        )
        # Optional: kick dispatcher. We don't call here to keep the poller
        # transaction light — the GHA workflow runs dispatch on the next tick.
    else:
        execute(
            "UPDATE bot9_editions SET status='failed', updated_at=now() WHERE id=%s",
            (eid,),
        )
        execute(
            "INSERT INTO bot9_rejected (ref_kind, ref_id, reason) VALUES ('edition', %s, 'human_tap')",
            (eid,),
        )
        send_message(f"[BOT9] edition {eid} rejected by @{user}")


# Register for the exact outer+inner prefixes the shared poller dispatches.
register_callback("approve:b9:t:", _on_topic)
register_callback("reject:b9:t:",  _on_topic)
register_callback("approve:b9:n:", _on_edition)
register_callback("reject:b9:n:",  _on_edition)


def _pending_items() -> list[PendingItem]:
    out: list[PendingItem] = []
    try:
        for r in fetch_all(
            "SELECT id, title FROM bot9_topics "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot9", item_id=str(r["id"]),
                title=f"Topic: {(r.get('title') or '')[:50]}",
                subtitle="newsletter topic pending",
                approve_cb=f"approve:b9:t:{r['id']}",
                reject_cb=f"reject:b9:t:{r['id']}",
            ))
    except Exception:
        pass
    try:
        for r in fetch_all(
            "SELECT id, subject FROM bot9_editions "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot9", item_id=str(r["id"]),
                title=f"Edition: {(r.get('subject') or '')[:50]}",
                subtitle="newsletter edition pending",
                approve_cb=f"approve:b9:n:{r['id']}",
                reject_cb=f"reject:b9:n:{r['id']}",
            ))
    except Exception:
        pass
    return out


register_pending_provider(_pending_items)
