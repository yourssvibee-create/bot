"""Qualify phase — run Groq 5-axis scoring on every 'new' prospect, extract
public contact email, mark top-N as 'queued'.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot8.qualify")


def run(limit: int | None = None) -> dict[str, int]:
    """Score every unqualified prospect and promote top-N to 'queued'."""
    from .scorer import score_prospect
    from .email_extractor import extract

    limit = limit or _cfg.prospects_per_run()
    rows = fetch_all(
        """
        SELECT id, platform, handle, profile_url, follower_count, engagement_rate,
               niche, email
        FROM bot8_prospects
        WHERE status = 'new' AND score IS NULL
        ORDER BY scraped_at DESC
        LIMIT %s
        """,
        (limit * 3,),  # over-scan so top-N has room after rejects
    )
    scored = 0
    rejected = 0
    queued = 0
    for row in rows:
        try:
            score = score_prospect(dict(row))
        except Exception as e:  # noqa: BLE001
            log.warning("scorer failed for %s: %s", row["id"], e)
            continue
        scored += 1
        email = row.get("email")
        if not email:
            try:
                email = extract(dict(row))
            except Exception:  # noqa: BLE001
                email = None
        if score < _cfg.min_score_threshold():
            execute(
                "UPDATE bot8_prospects SET score = %s, status = 'rejected', email = COALESCE(%s, email) "
                "WHERE id = %s",
                (score, email, row["id"]),
            )
            execute(
                "INSERT INTO bot8_rejected(prospect_id, reason) VALUES (%s, %s)",
                (row["id"], f"low-score:{score}"),
            )
            rejected += 1
        else:
            execute(
                "UPDATE bot8_prospects SET score = %s, email = COALESCE(%s, email) "
                "WHERE id = %s",
                (score, email, row["id"]),
            )

    # Promote top-N by score into 'queued'.
    promoted = execute(
        """
        WITH top_n AS (
          SELECT id FROM bot8_prospects
          WHERE status = 'new' AND score >= %s
          ORDER BY score DESC NULLS LAST, scraped_at DESC
          LIMIT %s
        )
        UPDATE bot8_prospects SET status = 'queued'
        WHERE id IN (SELECT id FROM top_n)
        """,
        (_cfg.min_score_threshold(), limit),
    )
    queued = int(promoted or 0)
    log.info("qualify: scored=%d rejected=%d queued=%d", scored, rejected, queued)
    return {"scored": scored, "rejected": rejected, "queued": queued}
