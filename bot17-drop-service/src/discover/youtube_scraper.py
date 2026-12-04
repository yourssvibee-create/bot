"""YouTube Data API scraper for creator prospects.

Target: channels with 10k-500k subs posting >1 video/week in US/CA/UK/AU/NZ.
Returns a list of dicts to be fed into dtc_brand_scraper.py-compatible rows.
"""
from __future__ import annotations

import datetime as dt
from typing import Any, Iterable

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .. import config

YT_SEARCH = "https://www.googleapis.com/youtube/v3/search"
YT_CHANNELS = "https://www.googleapis.com/youtube/v3/channels"


def _api_key() -> str:
    return config.get("BOT17_YOUTUBE_API_KEY", required=True)  # type: ignore[return-value]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=20))
def _get(url: str, params: dict) -> dict:
    r = httpx.get(url, params=params, timeout=30)
    r.raise_for_status()
    return r.json()


def search_channels(
    keyword: str,
    *,
    region_codes: Iterable[str] = ("US", "CA", "GB", "AU", "NZ"),
    max_per_region: int = 50,
) -> list[dict[str, Any]]:
    """Search by keyword, keep only channels with 10k-500k subs."""
    if not config.has_youtube():
        return []
    out: list[dict[str, Any]] = []
    for region in region_codes:
        data = _get(
            YT_SEARCH,
            {
                "key": _api_key(),
                "part": "snippet",
                "q": keyword,
                "type": "channel",
                "regionCode": region,
                "maxResults": min(max_per_region, 50),
            },
        )
        ids = [item["snippet"]["channelId"] for item in data.get("items", [])]
        if not ids:
            continue
        detail = _get(
            YT_CHANNELS,
            {"key": _api_key(), "part": "snippet,statistics", "id": ",".join(ids)},
        )
        for ch in detail.get("items", []):
            stats = ch.get("statistics", {})
            subs = int(stats.get("subscriberCount", 0) or 0)
            if not (10_000 <= subs <= 500_000):
                continue
            out.append(
                {
                    "source": "youtube",
                    "handle": f"https://youtube.com/channel/{ch['id']}",
                    "platform": "youtube",
                    "display_name": ch["snippet"].get("title"),
                    "niche": keyword,
                    "last_activity": ch["snippet"].get("publishedAt"),
                    "meta": {
                        "subs": subs,
                        "video_count": int(stats.get("videoCount", 0) or 0),
                        "view_count": int(stats.get("viewCount", 0) or 0),
                        "region": region,
                    },
                }
            )
    return out


def posts_frequently(channel_id: str, *, min_per_week: float = 1.0) -> bool:
    """Approximate: >= min_per_week uploads over the last 30 days."""
    if not config.has_youtube():
        return False
    since = (dt.datetime.utcnow() - dt.timedelta(days=30)).isoformat("T") + "Z"
    data = _get(
        YT_SEARCH,
        {
            "key": _api_key(),
            "part": "id",
            "channelId": channel_id,
            "publishedAfter": since,
            "type": "video",
            "maxResults": 50,
        },
    )
    weeks = 30 / 7
    return (len(data.get("items", [])) / weeks) >= min_per_week
