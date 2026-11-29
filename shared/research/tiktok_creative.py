"""TikTok Creative Center via Firecrawl: trending commercial hashtags."""
from __future__ import annotations

import re
from typing import Any

from .cache import get_or_fetch
from .firecrawl_client import scrape


def scrape_popular_hashtags(region: str = "US", period: str = "7") -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = (
            "https://ads.tiktok.com/business/creativecenter/inspiration/popular/hashtag/en"
            f"?period={period}&countryCode={region}"
        )
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        tags = list(dict.fromkeys(re.findall(r"#([A-Za-z0-9_]{3,40})", md)))
        return {"region": region, "period_days": period, "hashtags_top": tags[:50]}

    return get_or_fetch("tiktok_creative", f"hashtags:{region}:{period}", _fetch)
