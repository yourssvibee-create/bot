"""Topic queue + SimHash dedup.

Pulls candidates from (1) Google Trends via shared/research, (2) Firecrawl of
SMB subreddits + competitor blogs, (3) manual seeds. SimHash within the
configured dedup window keeps us from re-covering ground.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, asdict
from typing import Iterable, Optional

try:
    from simhash import Simhash  # type: ignore
except Exception:  # dev-env without wheel
    Simhash = None  # type: ignore

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src.config import dedup_window_days

log = get_logger("bot9.topics")


ANGLES = (
    "smb-seo",
    "review-strategy",
    "birdeye-alt",
    "local-seo",
    "case-study",
)


@dataclass
class TopicCandidate:
    slug: str
    title: str
    angle: str
    seo_keyword: str
    source: str
    trend_score: Optional[float] = None


def _slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:80]


def _simhash_value(text: str) -> int | None:
    if Simhash is None:
        return None
    tokens = re.findall(r"[a-z0-9]+", text.lower())
    if not tokens:
        return None
    # 64-bit → signed int for Postgres BIGINT.
    val = int(Simhash(tokens).value)
    if val >= 2**63:
        val -= 2**64
    return val


def _hamming(a: int, b: int) -> int:
    return bin((a & 0xFFFFFFFFFFFFFFFF) ^ (b & 0xFFFFFFFFFFFFFFFF)).count("1")


def is_duplicate(title: str, *, threshold: int = 6) -> bool:
    """Return True if a topic with simhash within `threshold` bits exists
    inside the configured dedup window (default 60 days).
    """
    h = _simhash_value(title)
    if h is None:
        return False
    rows = fetch_all(
        """
        SELECT simhash FROM bot9_topics
        WHERE simhash IS NOT NULL
          AND created_at > now() - make_interval(days => %s)
        """,
        (dedup_window_days(),),
    )
    for r in rows:
        if r["simhash"] is not None and _hamming(h, int(r["simhash"])) <= threshold:
            return True
    return False


def enqueue(cand: TopicCandidate) -> int | None:
    if cand.angle not in ANGLES:
        raise ValueError(f"unknown angle: {cand.angle}")
    if is_duplicate(cand.title):
        log.info("bot9.topics.dup_skip", extra={"title": cand.title})
        return None

    row = fetch_one(
        """
        INSERT INTO bot9_topics
            (slug, title, angle, seo_keyword, simhash, trend_score, source)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        ON CONFLICT (slug) DO NOTHING
        RETURNING id
        """,
        (
            _slugify(cand.slug or cand.title),
            cand.title,
            cand.angle,
            cand.seo_keyword,
            _simhash_value(cand.title),
            cand.trend_score,
            cand.source,
        ),
    )
    return int(row["id"]) if row else None


def next_approved() -> dict | None:
    """Pop the next approved topic (FIFO)."""
    return fetch_one(
        """
        SELECT * FROM bot9_topics
        WHERE status = 'approved'
        ORDER BY id ASC
        LIMIT 1
        """,
    )


def mark_used(topic_id: int) -> None:
    execute(
        "UPDATE bot9_topics SET status='used', used_at=now() WHERE id=%s",
        (topic_id,),
    )


def reject(topic_id: int, reason: str) -> None:
    execute(
        "UPDATE bot9_topics SET status='rejected', rejected_reason=%s WHERE id=%s",
        (reason, topic_id),
    )
    execute(
        "INSERT INTO bot9_rejected (ref_kind, ref_id, reason) VALUES ('topic', %s, %s)",
        (topic_id, reason),
    )


def approve(topic_id: int) -> None:
    execute(
        "UPDATE bot9_topics SET status='approved' WHERE id=%s AND status='queued'",
        (topic_id,),
    )


def bulk_enqueue(cands: Iterable[TopicCandidate]) -> int:
    n = 0
    for c in cands:
        if enqueue(c) is not None:
            n += 1
    return n


__all__ = [
    "ANGLES",
    "TopicCandidate",
    "is_duplicate",
    "enqueue",
    "bulk_enqueue",
    "next_approved",
    "mark_used",
    "approve",
    "reject",
]
