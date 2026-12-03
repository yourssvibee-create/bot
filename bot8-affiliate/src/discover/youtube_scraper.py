"""YouTube scraper — finds micro-creators teaching SMB marketing / local SEO /
review-funnel playbooks. Uses YouTube Data API if BOT8_YOUTUBE_API_KEY is
set, otherwise Firecrawl on youtube.com search pages.
"""
from __future__ import annotations

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src import config as _cfg
from . import RawProspect

log = get_logger("bot8.discover.youtube")

QUERIES = [
    "google my business tutorial",
    "local SEO for small business",
    "how to get more google reviews",
    "online reputation management",
    "small business marketing 2026",
    "home services marketing",
]


def _api_key() -> str | None:
    k = get("BOT8_YOUTUBE_API_KEY") or get("YOUTUBE_API_KEY")
    return None if is_placeholder(k) else k


def scrape(limit: int = 50) -> list[RawProspect]:
    key = _api_key()
    if key:
        return _via_api(key, limit)
    return _via_firecrawl(limit)


def _via_api(key: str, limit: int) -> list[RawProspect]:
    out: list[RawProspect] = []
    per_q = max(1, limit // max(1, len(QUERIES)))
    seen: set[str] = set()
    with httpx.Client(timeout=15) as cx:
        for q in QUERIES:
            try:
                r = cx.get(
                    "https://www.googleapis.com/youtube/v3/search",
                    params={
                        "key": key,
                        "q": q,
                        "type": "channel",
                        "part": "snippet",
                        "maxResults": per_q,
                    },
                )
                r.raise_for_status()
            except Exception as e:  # noqa: BLE001
                log.warning("youtube search '%s' failed: %s", q, e)
                continue
            for item in r.json().get("items", []):
                sn = item.get("snippet", {})
                cid = (item.get("id") or {}).get("channelId")
                if not cid or cid in seen:
                    continue
                seen.add(cid)
                stats = _channel_stats(cx, cid, key)
                fc = stats.get("subscriber_count") or 0
                if fc < _cfg.min_follower_count() or fc > _cfg.max_follower_count():
                    continue
                handle = sn.get("channelTitle", cid)
                out.append(
                    RawProspect(
                        platform="youtube",
                        handle=handle,
                        profile_url=f"https://www.youtube.com/channel/{cid}",
                        follower_count=fc,
                        niche=_niche(q),
                        bio=sn.get("description"),
                    )
                )
                if len(out) >= limit:
                    return out
    return out


def _channel_stats(cx: httpx.Client, channel_id: str, key: str) -> dict:
    try:
        r = cx.get(
            "https://www.googleapis.com/youtube/v3/channels",
            params={"key": key, "id": channel_id, "part": "statistics"},
        )
        r.raise_for_status()
        items = r.json().get("items", [])
        if not items:
            return {}
        s = items[0].get("statistics", {})
        return {"subscriber_count": int(s.get("subscriberCount", 0) or 0)}
    except Exception:  # noqa: BLE001
        return {}


def _via_firecrawl(limit: int) -> list[RawProspect]:
    if not _cfg.has_firecrawl():
        return []
    try:
        from shared.research.firecrawl_client import search as fc_search  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return []
    out: list[RawProspect] = []
    for q in QUERIES:
        try:
            for h in fc_search(f"{q} site:youtube.com/channel", limit=5):
                url = h.get("url", "")
                if "/channel/" not in url:
                    continue
                handle = url.rsplit("/", 1)[-1]
                out.append(RawProspect(platform="youtube", handle=handle, profile_url=url, niche=_niche(q)))
                if len(out) >= limit:
                    return out
        except Exception:  # noqa: BLE001
            continue
    return out


def _niche(q: str) -> str:
    q = q.lower()
    if "review" in q: return "reputation"
    if "local seo" in q: return "local-seo"
    if "home services" in q: return "home-services"
    return "smb-marketing"
