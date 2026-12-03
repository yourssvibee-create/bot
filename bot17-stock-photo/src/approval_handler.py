"""Bot 17 handler for the shared Telegram approval poll.

Callback contract:
  b17:c:<concept_id>    approve/reject a concept candidate
  b17:ib:<concept_id>   approve/reject a full image batch for one concept

Shared poller wraps the data as `approve:b17:c:123` / `reject:b17:ib:123`.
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
from shared.db import execute, fetch_all
from shared.digest_registry import PendingItem, register_pending_provider
from shared.logging import get_logger
from shared.telegram import send_message

from src import config as _cfg  # noqa: F401  fires require_bot_id({"bot17"})

log = get_logger("bot17.approval")


# ─── Concept approval ────────────────────────────────────────────────────
def _on_concept(cq: dict[str, Any]) -> None:
    verb, _b17, _c, cid = cq["data"].split(":", 3)
    cid = int(cid)
    if verb == "approve":
        execute(
            "UPDATE bot17_concepts SET status='approved' WHERE id=%s AND status='queued'",
            (cid,),
        )
        send_message(f"[BOT17] concept {cid} approved")
    else:
        execute(
            "UPDATE bot17_concepts SET status='rejected', rejected_reason='human_tap' WHERE id=%s",
            (cid,),
        )
        execute(
            "INSERT INTO bot17_rejected (ref_kind, ref_id, reason) VALUES ('concept', %s, 'human_tap')",
            (cid,),
        )
        send_message(f"[BOT17] concept {cid} rejected")


# ─── Image batch approval (per concept) ──────────────────────────────────
def _on_image_batch(cq: dict[str, Any]) -> None:
    verb, _b17, _ib, cid = cq["data"].split(":", 3)
    cid = int(cid)
    user = cq.get("from", {}).get("username") or str(cq.get("from", {}).get("id", "?"))
    ts = datetime.now(timezone.utc)
    if verb == "approve":
        execute(
            """
            UPDATE bot17_images
            SET status='approved', approved_at=%s, approved_by=%s
            WHERE concept_id=%s AND status='metadata'
            """,
            (ts, user, cid),
        )
        send_message(f"[BOT17] image batch for concept {cid} approved by @{user}")
    else:
        execute(
            """
            UPDATE bot17_images
            SET status='rejected'
            WHERE concept_id=%s AND status='metadata'
            """,
            (cid,),
        )
        execute(
            "INSERT INTO bot17_rejected (ref_kind, ref_id, reason) VALUES ('image', %s, 'human_tap')",
            (cid,),
        )
        send_message(f"[BOT17] image batch for concept {cid} rejected by @{user}")


# ─── Register with the shared poller (longest-prefix wins) ───────────────
register_callback("approve:b17:ib:", _on_image_batch)
register_callback("reject:b17:ib:",  _on_image_batch)
register_callback("approve:b17:c:",  _on_concept)
register_callback("reject:b17:c:",   _on_concept)


def _pending_items() -> list[PendingItem]:
    out: list[PendingItem] = []
    try:
        for r in fetch_all(
            "SELECT id, prompt FROM bot17_concepts "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot17", item_id=str(r["id"]),
                title=f"Concept: {(r.get('prompt') or '')[:50]}",
                subtitle="stock concept pending",
                approve_cb=f"approve:b17:c:{r['id']}",
                reject_cb=f"reject:b17:c:{r['id']}",
            ))
    except Exception:
        pass
    try:
        for r in fetch_all(
            "SELECT id, concept_id FROM bot17_images "
            "WHERE status = 'pending' ORDER BY created_at DESC LIMIT 5"
        ):
            out.append(PendingItem(
                bot="bot17", item_id=str(r["id"]),
                title=f"Image batch: {str(r.get('concept_id') or '')[:20]}",
                subtitle="rendered images pending",
                approve_cb=f"approve:b17:ib:{r['id']}",
                reject_cb=f"reject:b17:ib:{r['id']}",
            ))
    except Exception:
        pass
    return out


register_pending_provider(_pending_items)
