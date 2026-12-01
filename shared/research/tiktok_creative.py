"""TikTok content research via Firecrawl.

Two modes:
  - scrape_popular_hashtags(region, period) — generic commercial hashtags
  - scrape_for_topic(query)                 — content angles for a specific
    service (captions, hooks, hashtags of top videos matching the query).

Used by bot14's spec_generator to inspire gig copy with content patterns
that are proven to perform on TikTok for the same service.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from .cache import get_or_fetch
from .firecrawl_client import scrape

_HASHTAG_RE = re.compile(r"#([A-Za-z0-9_]{3,40})")
# TikTok web search surfaces caption lines as short paragraphs.
_CAPTION_RE = re.compile(r"^(.{15,180})$", re.M)
# Hook phrases that commonly open high-performing TikToks about services.
_HOOK_PHRASES = (
    "pov:", "wait until", "the secret to", "nobody talks about",
    "how to", "this is why", "i will show you", "the only way",
)


def scrape_popular_hashtags(region: str = "US", period: str = "7") -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = (
            "https://ads.tiktok.com/business/creativecenter/inspiration/popular/hashtag/en"
            f"?period={period}&countryCode={region}"
        )
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        tags = list(dict.fromkeys(_HASHTAG_RE.findall(md)))
        return {"region": region, "period_days": period, "hashtags_top": tags[:50]}

    return get_or_fetch("tiktok_creative", f"hashtags:{region}:{period}", _fetch)


def scrape_for_topic(query: str) -> dict[str, Any]:
    """Pull top TikTok results matching `query` and extract content patterns."""
    def _fetch() -> dict[str, Any]:
        url = f"https://www.tiktok.com/search?q={quote(query)}"
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""

        hashtags = list(dict.fromkeys(_HASHTAG_RE.findall(md)))[:25]
        # Captions: lines that look like real human copy, drop URL/garbage lines.
        caption_candidates = _CAPTION_RE.findall(md)
        captions: list[str] = []
        for c in caption_candidates:
            s = c.strip()
            if not s or len(s) < 20:
                continue
            if s.startswith(("http", "www.", "[", "![", "|", "---")):
                continue
            if s.count("|") > 2 or s.count("`") > 2:
                continue
            captions.append(s)
            if len(captions) >= 15:
                break
        # Hooks = captions that start with a known high-performing hook phrase.
        lowered = [c.lower() for c in captions]
        hooks = [c for c, lc in zip(captions, lowered)
                 if any(lc.startswith(h) for h in _HOOK_PHRASES)][:8]
        return {
            "query": query,
            "top_captions": captions,
            "winning_hooks": hooks,
            "hashtags": hashtags,
        }

    return get_or_fetch("tiktok_creative", f"topic:{query}", _fetch)
