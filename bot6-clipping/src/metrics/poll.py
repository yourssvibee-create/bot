"""Poll views / likes / comments / shares per posted clip.

Fetcher matrix:
    youtube    — Data API v3 videos.list?part=statistics (API key only).
    tiktok     — oEmbed endpoint exposes nothing useful; counts require
                 the display API w/ OAuth. We open the post page as a
                 headless HTTP GET and parse the og: SIGI_STATE JSON blob
                 when the HTML contains it, else leave the row alone.
    instagram  — same story as TikTok; we rely on bot2's Playwright
                 adapter's `verify_posted` path for a cheap "still alive"
                 check and defer true view counts to the Meta Graph API
                 once an app review goes through.
    facebook   — public Reel permalinks expose no counts without Graph
                 API; placeholder parser kept symmetric so the dispatcher
                 doesn't short-circuit on a missing branch.

Every fetcher returns a MetricsSnap(views, likes, comments, shares) with
0s for any field it couldn't resolve — the poller only writes a column
if the fetched value is strictly greater than the stored one.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Optional

import httpx

from shared.config import get, is_placeholder
from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot6.metrics.poll")


@dataclass
class MetricsSnap:
    views: int = 0
    likes: int = 0
    comments: int = 0
    shares: int = 0


# ─── YouTube (Data API v3) ──────────────────────────────────────────────

_YT_ID_RX = re.compile(r"(?:youtu\.be/|youtube\.com/(?:shorts/|watch\?v=))([\w-]{11})")


def _yt_video_id(url: str) -> Optional[str]:
    m = _YT_ID_RX.search(url or "")
    return m.group(1) if m else None


def fetch_youtube(url: str) -> MetricsSnap:
    vid = _yt_video_id(url)
    key = get("BOT6_YOUTUBE_API_KEY")
    if not vid or not key or is_placeholder(key):
        return MetricsSnap()
    try:
        r = httpx.get(
            "https://www.googleapis.com/youtube/v3/videos",
            params={"part": "statistics", "id": vid, "key": key},
            timeout=20.0,
        )
        if r.status_code != 200:
            log.warning("yt stats %s: %s", r.status_code, r.text[:200])
            return MetricsSnap()
        items = r.json().get("items") or []
        if not items:
            return MetricsSnap()
        s = items[0].get("statistics") or {}
        return MetricsSnap(
            views=int(s.get("viewCount") or 0),
            likes=int(s.get("likeCount") or 0),
            comments=int(s.get("commentCount") or 0),
            shares=0,  # YouTube doesn't expose share count publicly.
        )
    except Exception as e:  # noqa: BLE001
        log.warning("yt fetch error: %s", e)
        return MetricsSnap()


# ─── TikTok (best-effort HTML parse) ────────────────────────────────────

_TT_STATS_RX = re.compile(
    r'"stats":\{"diggCount":(\d+),"shareCount":(\d+),"commentCount":(\d+),"playCount":(\d+)'
)


def fetch_tiktok(url: str) -> MetricsSnap:
    if not url:
        return MetricsSnap()
    try:
        r = httpx.get(
            url,
            headers={"User-Agent": "Mozilla/5.0 (bot6-metrics/0.1)"},
            timeout=20.0,
            follow_redirects=True,
        )
        if r.status_code != 200:
            return MetricsSnap()
        m = _TT_STATS_RX.search(r.text)
        if not m:
            return MetricsSnap()
        likes, shares, comments, views = (int(x) for x in m.groups())
        return MetricsSnap(views=views, likes=likes, comments=comments, shares=shares)
    except Exception as e:  # noqa: BLE001
        log.warning("tiktok fetch error: %s", e)
        return MetricsSnap()


# ─── Instagram / Facebook placeholders ──────────────────────────────────

def fetch_instagram(_url: str) -> MetricsSnap:
    return MetricsSnap()


def fetch_facebook(_url: str) -> MetricsSnap:
    return MetricsSnap()


_FETCHERS = {
    "youtube": fetch_youtube,
    "tiktok": fetch_tiktok,
    "instagram": fetch_instagram,
    "facebook": fetch_facebook,
}


# ─── Writer ─────────────────────────────────────────────────────────────

def _max_merge(cur: int, new: int) -> int:
    """Metrics never decrease — a parsing hiccup must not clobber a real
    higher number we saw earlier."""
    return new if new > cur else cur


def poll_once(limit: int = 200) -> int:
    rows = fetch_all(
        "SELECT id, platform, post_url, views, likes, comments, shares "
        "FROM bot6_posts "
        "WHERE status='posted' AND post_url IS NOT NULL "
        "  AND (last_metric_at IS NULL OR last_metric_at < NOW() - INTERVAL '30 minutes') "
        "ORDER BY posted_at DESC LIMIT %s",
        (limit,),
    )
    updated = 0
    for r in rows:
        fn = _FETCHERS.get(r["platform"])
        if not fn:
            continue
        snap = fn(r["post_url"])
        new_views = _max_merge(r["views"] or 0, snap.views)
        new_likes = _max_merge(r["likes"] or 0, snap.likes)
        new_comments = _max_merge(r["comments"] or 0, snap.comments)
        new_shares = _max_merge(r["shares"] or 0, snap.shares)
        execute(
            "UPDATE bot6_posts SET views=%s, likes=%s, comments=%s, shares=%s, "
            "last_metric_at=NOW() WHERE id=%s",
            (new_views, new_likes, new_comments, new_shares, r["id"]),
        )
        updated += 1
    return updated
