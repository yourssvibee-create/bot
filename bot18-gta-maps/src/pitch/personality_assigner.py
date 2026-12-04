"""Assign a map personality to a creator without colliding with competitors.

Rule: two creators in the same `competitor_bucket` never get the same
personality within a rolling 30-day window.
"""
from __future__ import annotations

import hashlib
from datetime import datetime, timedelta, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot18.pitch.personality")

PERSONALITIES = ("face_to_face", "troll", "chase", "height_climb")

# style-signal → preferred personality (tie-break only, not absolute)
_STYLE_PREF = {
    "chaos":    "troll",
    "racing":   "face_to_face",
    "roleplay": "chase",
    "stunt":    "height_climb",
}


def _bucket_for(creator: dict) -> str:
    """Competitor bucket = platform + coarse follower band + primary category."""
    plat = creator.get("platform", "unknown")
    f = int(creator.get("followers") or 0)
    band = "lt10k" if f < 10_000 else "lt100k" if f < 100_000 else "lt1m" if f < 1_000_000 else "ge1m"
    cat = (creator.get("primary_category") or "variety").lower().replace(" ", "_")
    return f"{plat}:{band}:{cat}"


def _recent_taken(bucket: str, since: datetime) -> set[str]:
    rows = fetch_all(
        """
        SELECT personality FROM bot18_personality_assignment_log
        WHERE competitor_bucket = %s AND assigned_at >= %s
        """,
        (bucket, since),
    )
    return {r["personality"] for r in rows}


def assign(*, creator: dict, map_row: dict, style_signal: str | None = None) -> str | None:
    """Return a personality string, or None if the creator was already assigned
    one for this map (idempotent)."""
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=30)
    bucket = _bucket_for(creator)

    existing = fetch_all(
        "SELECT personality FROM bot18_personality_assignment_log "
        "WHERE creator_id = %s AND map_id = %s",
        (creator["id"], map_row["id"]),
    )
    if existing:
        return existing[0]["personality"]

    taken = _recent_taken(bucket, cutoff)
    pref = _STYLE_PREF.get((style_signal or "").lower())
    order = [pref] if pref else []
    # deterministic fallback by handle
    h = int(hashlib.sha256((creator.get("handle") or "").encode()).hexdigest(), 16)
    rest = [p for p in PERSONALITIES if p != pref]
    rest.sort(key=lambda p: (p + str(h)))
    order.extend(rest)

    for p in order:
        if p and p not in taken:
            execute(
                """
                INSERT INTO bot18_personality_assignment_log
                  (creator_id, map_id, personality, competitor_bucket)
                VALUES (%s, %s, %s, %s)
                ON CONFLICT (creator_id, map_id) DO NOTHING
                """,
                (creator["id"], map_row["id"], p, bucket),
            )
            log.info("assigned", extra={"handle": creator.get("handle"), "p": p, "bucket": bucket})
            return p

    log.warning("all_personalities_taken", extra={"bucket": bucket})
    return None


__all__ = ["PERSONALITIES", "assign"]
