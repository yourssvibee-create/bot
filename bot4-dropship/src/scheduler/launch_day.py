"""Day 1 launch cadence — turn one product's assets into a timestamped plan.

Per the brief, a product's launch day ships exactly:

  tiktok          6 posts, staggered 2-hour gaps (all 6 hook variants)
  instagram       6 reels, same videos re-cut for Reels aspect
  youtube_shorts  3 posts, top 3 hooks only
  pinterest       15 pins, staggered over 48 hours
  reddit          1 review-style post in one US buy-sell sub
  facebook_mp     8 listings, 5 US cities + 3 CA cities
  x               1 post, winning hook
  threads         2 posts

The scheduler takes a product's 6 hooks and returns a list of
`ScheduledPost` items with ISO timestamps, ready to feed the dispatch
router. It does not call Bot 2 — only arranges the queue.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Iterable

from src.content.hook_generator import Hook

# FB Marketplace city list from the brief, in order.
_FB_CITIES: tuple[str, ...] = (
    "New York, NY", "Los Angeles, CA", "Chicago, IL",
    "Houston, TX", "Phoenix, AZ",
    "Toronto, ON", "Vancouver, BC", "Montreal, QC",
)


@dataclass(frozen=True)
class ScheduledPost:
    platform: str
    hook_index: int                 # 0..5 — which of the six hooks drives this post
    scheduled_at: datetime          # UTC
    extra: dict                     # e.g. {"city": "New York, NY"} for FB


def _even_space(count: int, start: datetime, window_hours: float) -> list[datetime]:
    if count <= 0:
        return []
    if count == 1:
        return [start]
    gap = timedelta(hours=window_hours / (count - 1))
    return [start + gap * i for i in range(count)]


def plan_launch_day(
    hooks: Iterable[Hook],
    *,
    start: datetime | None = None,
) -> list[ScheduledPost]:
    """Return the full 42-item (6+6+3+15+1+8+1+2) launch-day plan.

    hooks:  the six Hooks in family order (pain_visible … question).
    start:  Day-1 anchor (defaults to now, UTC). All timestamps roll off this.
    """
    hook_list = list(hooks)
    if len(hook_list) != 6:
        raise ValueError(f"launch_day expects exactly 6 hooks, got {len(hook_list)}")
    t0 = (start or datetime.now(timezone.utc)).astimezone(timezone.utc)
    plan: list[ScheduledPost] = []

    # TikTok — 6 posts every 2 hours, one hook each.
    for i in range(6):
        plan.append(ScheduledPost("tiktok", i, t0 + timedelta(hours=2 * i), {}))

    # Instagram Reels — 6 posts, same hook mapping, offset by 15 min so the
    # Instagram feed doesn't look lockstep with TikTok.
    for i in range(6):
        plan.append(ScheduledPost("instagram", i,
                                  t0 + timedelta(hours=2 * i, minutes=15), {}))

    # YouTube Shorts — top 3 hooks (indices 0, 1, 3 = pain / outcome / controversy,
    # the three that empirically produce the strongest click-through on YT),
    # staggered 4 hours apart.
    yt_indices = (0, 1, 3)
    for n, idx in enumerate(yt_indices):
        plan.append(ScheduledPost("youtube_shorts", idx,
                                  t0 + timedelta(hours=4 * n + 1), {}))

    # Pinterest — 15 pins over 48 hours, rotating through hooks 0..5.
    for n, when in enumerate(_even_space(15, t0 + timedelta(minutes=30), 48.0)):
        plan.append(ScheduledPost("pinterest", n % 6, when, {"pin_index": n}))

    # Reddit — 1 review-style post, hook 0 (pain_visible lands best there),
    # 3 hours after T0 so the subreddit's morning crowd catches it.
    plan.append(ScheduledPost("reddit", 0, t0 + timedelta(hours=3),
                              {"sub": "r/shutupandtakemymoney"}))

    # Facebook Marketplace — 8 listings, one per city, back-to-back the
    # first hour (Marketplace likes density of local presence).
    for n, city in enumerate(_FB_CITIES):
        plan.append(ScheduledPost("facebook_marketplace", 0,
                                  t0 + timedelta(minutes=5 * n),
                                  {"city": city}))

    # X — 1 post, hook 3 (controversy) 6 hours in, when the first TikTok
    # has 4-ish hours of signal to read.
    plan.append(ScheduledPost("x", 3, t0 + timedelta(hours=6), {}))

    # Threads — 2 posts, hooks 0 + 1, spaced 4 hours.
    plan.append(ScheduledPost("threads", 0, t0 + timedelta(hours=2, minutes=30), {}))
    plan.append(ScheduledPost("threads", 1, t0 + timedelta(hours=6, minutes=30), {}))

    return plan


def summary_counts(plan: list[ScheduledPost]) -> dict[str, int]:
    out: dict[str, int] = {}
    for p in plan:
        out[p.platform] = out.get(p.platform, 0) + 1
    return out


__all__ = ["ScheduledPost", "plan_launch_day", "summary_counts"]
