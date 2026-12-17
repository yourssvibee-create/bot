"""Per-platform, per-account daily rate limiting at 30% of documented max.

Enforced at the dispatcher.post() boundary. Day boundary = UTC midnight.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone

from ..db import execute, fetch_one
from ..logging import get_logger

log = get_logger("resilience.rate_limiter")


@dataclass(frozen=True)
class Limit:
    posts_per_day: int
    engagements_per_day: int


# 30% of each platform's documented hard cap.
LIMITS: dict[str, Limit] = {
    "linkedin":  Limit(posts_per_day=3,  engagements_per_day=5),
    "reddit":    Limit(posts_per_day=10, engagements_per_day=20),
    # Pinterest: interim 10/day TOTAL cap across the fleet until
    # shared/pinterest_cadence_router.py is built (Day 19 drift #1).
    # Per-bot caps live in each bot's voice-pack (bot10 10/day own
    # account, bot13 3/day, bot16 2/day). Raise this only when the
    # router can enforce FIFO weighting between bots.
    "pinterest": Limit(posts_per_day=10, engagements_per_day=100),
    "instagram": Limit(posts_per_day=3,  engagements_per_day=50),
    "x":         Limit(posts_per_day=10, engagements_per_day=50),
}


def _today_utc() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


def can_post(account_id: str, platform: str) -> tuple[bool, int]:
    """Return (allowed, posts_used_today). The caller uses the second value
    for logging and to decide whether to warn the user that the pool is
    nearly exhausted."""
    cap = LIMITS[platform].posts_per_day
    row = fetch_one(
        """
        SELECT COUNT(*) AS n
        FROM bot11_posts
        WHERE account_id = %s
          AND status = 'posted'
          AND posted_at::date = (NOW() AT TIME ZONE 'utc')::date
        """,
        (account_id,),
    )
    used = int(row["n"]) if row else 0
    return (used < cap, used)


def record_post(account_id: str) -> None:
    """Called after a successful post. Keeps `daily_post_count` roughly
    accurate for dashboards; the authoritative count is bot11_posts."""
    execute(
        """
        UPDATE bot11_accounts
        SET daily_post_count = daily_post_count + 1,
            last_post_at = NOW()
        WHERE id = %s
        """,
        (account_id,),
    )


def reset_daily_counters() -> None:
    """Idempotent daily reset; the UTC-midnight cron calls it."""
    execute("UPDATE bot11_accounts SET daily_post_count = 0")
    log.info("rate_limiter.daily_reset done")
