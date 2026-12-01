"""Telegram callback poller — reads getUpdates, routes b6:* callbacks.

Runs in a cron/loop (every minute is plenty). Maintains a cursor in
bot6_sessions.account_id='tg_offset' to avoid re-processing updates and
to survive restarts.

Callback contract (set in src/approval/notify.py):
    b6:approve:<clip_id>:<a|b|c>
    b6:reject:<clip_id>

Side effects:
    approve -> bot6_clips.approved_at=NOW(), approved_by='telegram:<variant>',
               status='ready'  (dispatcher picks it up)
    reject  -> bot6_clips.status='failed'
               bot6_rejected row with reason='telegram_reject'
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger
from shared.telegram import answer_callback_query, get_updates

log = get_logger("bot6.approval.poller")

OFFSET_KEY = "bot6_tg_offset"


def _get_offset() -> int:
    row = fetch_one(
        "SELECT last_validated_at, expires_at FROM bot6_sessions "
        "WHERE account_id=%s LIMIT 1", (OFFSET_KEY,),
    )
    if not row:
        return 0
    # We stash the numeric offset in `expires_at`'s epoch seconds — hack,
    # but it keeps us from needing another table.
    import datetime as dt
    ts = row.get("expires_at")
    if not ts:
        return 0
    return int(dt.datetime.fromisoformat(str(ts).replace("Z", "+00:00")).timestamp())


def _set_offset(offset: int) -> None:
    import datetime as dt
    ts = dt.datetime.fromtimestamp(offset, tz=dt.timezone.utc).isoformat()
    row = fetch_one("SELECT id FROM bot6_sessions WHERE account_id=%s", (OFFSET_KEY,))
    if row:
        execute("UPDATE bot6_sessions SET expires_at=%s, last_validated_at=NOW() "
                "WHERE id=%s", (ts, row["id"]))
    else:
        execute("INSERT INTO bot6_sessions (account_id, expires_at, last_validated_at) "
                "VALUES (%s, %s, NOW())", (OFFSET_KEY, ts))


def parse_callback(data: str) -> dict[str, str] | None:
    """Return {action, clip_id, variant?} or None if not one of ours."""
    if not data.startswith("b6:"):
        return None
    parts = data.split(":")
    if len(parts) < 3:
        return None
    action = parts[1]
    clip_id = parts[2]
    if action == "approve" and len(parts) >= 4:
        return {"action": "approve", "clip_id": clip_id, "variant": parts[3]}
    if action == "reject":
        return {"action": "reject", "clip_id": clip_id, "variant": ""}
    return None


def handle_callback(cb: dict[str, Any]) -> str:
    """Return a short ack text to show in Telegram's toast."""
    parsed = parse_callback(cb.get("data", ""))
    if not parsed:
        return "unknown callback"

    cid = parsed["clip_id"]
    row = fetch_one("SELECT id, status, approved_at FROM bot6_clips WHERE id=%s", (cid,))
    if not row:
        return f"clip {cid[:8]} not found"

    if parsed["action"] == "approve":
        if row.get("approved_at"):
            return f"already approved {cid[:8]}"
        execute(
            "UPDATE bot6_clips SET approved_at=NOW(), "
            "approved_by=%s, status='ready' WHERE id=%s",
            (f"telegram:{parsed['variant']}", cid),
        )
        return f"approved {cid[:8]} variant {parsed['variant'].upper()}"

    # reject path
    execute("UPDATE bot6_clips SET status='failed', approved_by='telegram:reject' "
            "WHERE id=%s", (cid,))
    execute(
        "INSERT INTO bot6_rejected (candidate_id, rejected_by, reason) "
        "SELECT candidate_id, 'telegram', 'operator_rejected' "
        "FROM bot6_clips WHERE id=%s",
        (cid,),
    )
    return f"rejected {cid[:8]}"


def poll_once() -> int:
    offset = _get_offset()
    updates = get_updates(offset=offset)
    if not updates:
        return 0
    handled = 0
    max_uid = offset
    for u in updates:
        max_uid = max(max_uid, int(u.get("update_id", 0)) + 1)
        cb = u.get("callback_query")
        if not cb:
            continue
        ack = handle_callback(cb)
        try:
            answer_callback_query(cb.get("id", ""), text=ack)
        except Exception:  # noqa: BLE001
            pass
        handled += 1
    if max_uid > offset:
        _set_offset(max_uid)
    return handled
