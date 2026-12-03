"""Discover phase — scrape micro-influencer prospects across 6 surfaces.

Each scraper returns a list of RawProspect dicts the pipeline writes into
bot8_prospects via upsert_prospect().
"""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime
from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

log = get_logger("bot8.discover")


@dataclass
class RawProspect:
    platform: str
    handle: str
    profile_url: str
    follower_count: int | None = None
    engagement_rate: float | None = None
    niche: str | None = None
    bio: str | None = None
    recent_posts: list[str] | None = None
    last_post_at: datetime | None = None
    email: str | None = None

    def as_row(self) -> dict[str, Any]:
        d = asdict(self)
        d.pop("bio", None)
        d.pop("recent_posts", None)
        return d


def upsert_prospect(p: RawProspect) -> str | None:
    """Idempotent on (platform, handle). Returns id if newly inserted or
    updated with fresh fields; None on no-op."""
    row = fetch_one(
        """
        INSERT INTO bot8_prospects
          (platform, handle, profile_url, follower_count, engagement_rate,
           niche, email, last_post_at, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,'new')
        ON CONFLICT (platform, handle) DO UPDATE SET
          follower_count    = COALESCE(EXCLUDED.follower_count, bot8_prospects.follower_count),
          engagement_rate   = COALESCE(EXCLUDED.engagement_rate, bot8_prospects.engagement_rate),
          niche             = COALESCE(EXCLUDED.niche, bot8_prospects.niche),
          email             = COALESCE(EXCLUDED.email, bot8_prospects.email),
          last_post_at      = COALESCE(EXCLUDED.last_post_at, bot8_prospects.last_post_at),
          profile_url       = EXCLUDED.profile_url,
          scraped_at        = NOW()
        RETURNING id
        """,
        (
            p.platform,
            p.handle,
            p.profile_url,
            p.follower_count,
            p.engagement_rate,
            p.niche,
            p.email,
            p.last_post_at,
        ),
    )
    return str(row["id"]) if row else None


# Public: scrape-all orchestration used by orchestrator.discover
def run_all(limit_per_platform: int = 50) -> dict[str, int]:
    """Walk every scraper, report counts inserted per platform."""
    from . import (
        instagram_scraper,
        linkedin_scraper,
        reddit_scraper,
        tiktok_scraper,
        x_scraper,
        youtube_scraper,
    )

    results: dict[str, int] = {}
    for name, mod in [
        ("x", x_scraper),
        ("linkedin", linkedin_scraper),
        ("youtube", youtube_scraper),
        ("tiktok", tiktok_scraper),
        ("instagram", instagram_scraper),
        ("reddit", reddit_scraper),
    ]:
        try:
            found = mod.scrape(limit=limit_per_platform)
        except Exception as e:  # noqa: BLE001
            log.exception("scraper %s failed", name)
            results[name] = -1
            continue
        count = 0
        for p in found:
            if upsert_prospect(p):
                count += 1
        results[name] = count
        log.info("discover.%s: %d prospects", name, count)
    return results
