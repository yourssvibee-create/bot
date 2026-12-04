"""Rapid-response priority queue for breaking moments.

Brief rules (per brand):
- Controversies: MAX priority. <24h relevance. <90-min publish-or-dead.
- GTA6Vault:    HIGH priority. 24-48h window. RP drama = <90-min clip-and-ship.
- ViralClips:   MEDIUM priority. 72h window.

The normal pipeline is batched (nightly discovery -> scored queue ->
peak-time upload). Rapid-response bypasses the peak-time scheduler for
clips flagged `is_breaking=true` by signals/detector, pushing them
through the gate within 90 minutes of source publish.

This module exposes:
- classify(candidate) -> Priority with a deadline
- next_due() -> next candidate ready for immediate render+publish
- is_dead(candidate) -> candidate missed its window; demote or kill
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import IntEnum
from typing import Optional

from shared.db import execute, fetch_all
from shared.logging import get_logger

from ..brands import Brand

log = get_logger("bot6.scheduler.rapid_response")


class Priority(IntEnum):
    MAX = 0     # Controversies breaking drama
    HIGH = 1    # GTA6Vault new RP drama / major moment
    MEDIUM = 2  # ViralClips normal
    LOW = 3     # anything stale


# Hard deadline from the moment the SOURCE was published, in minutes.
_PUBLISH_DEADLINE_MIN: dict[Priority, int] = {
    Priority.MAX: 90,
    Priority.HIGH: 90,
    Priority.MEDIUM: 72 * 60,  # 72h
    Priority.LOW: 7 * 24 * 60,
}

# Relevance window from source publish, after which the clip is dead
# (deleted from the queue, not uploaded).
_RELEVANCE_WINDOW_HOURS: dict[Brand, int] = {
    "controversies": 24,
    "gta6vault": 48,
    "viralclips": 72,
}


@dataclass(frozen=True)
class Classified:
    candidate_id: str
    brand: Brand
    priority: Priority
    deadline_utc: datetime
    source_published_utc: datetime


def classify(
    *,
    candidate_id: str,
    brand: Brand,
    source_published_utc: datetime,
    is_breaking: bool,
) -> Classified:
    """Compute priority + deadline for one candidate.

    `is_breaking` comes from signals/detector (chat-velocity spike OR
    r/LivestreamFail post <2h old OR source upload <1h old).
    """
    if is_breaking and brand == "controversies":
        pr = Priority.MAX
    elif is_breaking and brand == "gta6vault":
        pr = Priority.HIGH
    elif brand == "viralclips":
        pr = Priority.MEDIUM
    else:
        pr = Priority.MEDIUM if is_breaking else Priority.LOW

    deadline = source_published_utc + timedelta(minutes=_PUBLISH_DEADLINE_MIN[pr])
    return Classified(
        candidate_id=candidate_id,
        brand=brand,
        priority=pr,
        deadline_utc=deadline,
        source_published_utc=source_published_utc,
    )


def is_dead(classified: Classified, *, now: Optional[datetime] = None) -> bool:
    """True once the source has aged past its brand's relevance window."""
    now = now or datetime.now(timezone.utc)
    window_h = _RELEVANCE_WINDOW_HOURS[classified.brand]
    return now >= classified.source_published_utc + timedelta(hours=window_h)


async def enqueue(classified: Classified) -> None:
    """Upsert the candidate into bot6_priority_queue with its deadline."""
    await execute(
        """
        INSERT INTO bot6_priority_queue
          (candidate_id, brand, priority, deadline_utc, source_published_utc, status)
        VALUES (%s, %s, %s, %s, %s, 'queued')
        ON CONFLICT (candidate_id) DO UPDATE SET
          priority = EXCLUDED.priority,
          deadline_utc = EXCLUDED.deadline_utc
        """,
        (
            classified.candidate_id,
            classified.brand,
            int(classified.priority),
            classified.deadline_utc,
            classified.source_published_utc,
        ),
    )


async def next_due(*, limit: int = 1) -> list[str]:
    """Return candidate_ids ready for IMMEDIATE render+publish, ordered
    by (priority asc, deadline asc). Called by a short-interval worker
    (every 2-3 min) so <90-min deadlines hit."""
    rows = await fetch_all(
        """
        SELECT candidate_id
          FROM bot6_priority_queue
         WHERE status = 'queued'
           AND deadline_utc >= NOW()
         ORDER BY priority ASC, deadline_utc ASC
         LIMIT %s
        """,
        (limit,),
    )
    return [r["candidate_id"] for r in rows]


async def reap_expired() -> int:
    """Flip rows past deadline to 'dead'. Returns reaped count."""
    rows = await fetch_all(
        """
        UPDATE bot6_priority_queue
           SET status = 'dead'
         WHERE status = 'queued'
           AND deadline_utc < NOW()
        RETURNING candidate_id
        """,
    )
    if rows:
        log.info("rapid_response_reaped count=%s", len(rows))
    return len(rows)
