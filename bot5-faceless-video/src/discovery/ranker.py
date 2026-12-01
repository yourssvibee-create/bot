"""Rank discovered topics and persist new ones to bot5_topics.

Score formula (simple, tunable later):
    ranked = 0.7 * demand + 0.3 * (1 - competition)

Demand = source raw_signal. Competition is proxied by yt_suggest rank
position (early suggestions = heavy competition). Reddit/pytrends get a
neutral 0.5 competition baseline — demand carries them.
"""
from __future__ import annotations

from .sources import DiscoveredTopic, all_sources
from shared.db import execute
from shared.logging import get_logger

log = get_logger("bot5.discovery.ranker")


def _competition(t: DiscoveredTopic) -> float:
    if t.source == "yt_suggest":
        # First suggestion is the most competitive; rank pre-sorted by raw_signal.
        return max(t.raw_signal, 0.2)
    return 0.5


def score(t: DiscoveredTopic) -> float:
    return round(0.7 * t.raw_signal + 0.3 * (1.0 - _competition(t)), 4)


def rank_and_persist(
    niche_id: str,
    seeds: list[str],
    subreddits: list[str],
    *,
    top_n: int = 20,
) -> int:
    """Discover, rank, and INSERT ... ON CONFLICT DO NOTHING. Returns new rows."""
    raw = all_sources(seeds, subreddits)
    if not raw:
        log.info("no candidates discovered for niche=%s", niche_id)
        return 0

    scored = sorted(
        (
            (t, score(t), _competition(t))
            for t in raw
        ),
        key=lambda x: x[1],
        reverse=True,
    )[:top_n]

    inserted = 0
    for t, s, comp in scored:
        try:
            execute(
                """
                INSERT INTO bot5_topics
                  (niche_id, title, source, demand_score, competition_score, ranked_score, status)
                VALUES (%s, %s, %s, %s, %s, %s, 'new')
                ON CONFLICT (niche_id, title) DO NOTHING
                """,
                (niche_id, t.title, t.source, t.raw_signal, comp, s),
            )
            inserted += 1
        except Exception as e:  # noqa: BLE001
            log.warning("insert failed for %s: %s", t.title[:60], e)
    log.info("niche=%s: %d candidates scored, %d attempted insert", niche_id, len(scored), inserted)
    return inserted
