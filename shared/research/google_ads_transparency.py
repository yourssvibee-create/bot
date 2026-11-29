"""Google Ads Transparency Center via Firecrawl: # advertisers per topic."""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from .cache import get_or_fetch
from .firecrawl_client import scrape


def scrape_topic(topic: str, *, region: str = "US") -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = f"https://adstransparency.google.com/?region={region}&topic={quote(topic)}"
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        # Fuzzy: advertiser names appear as bullet/line items — count unique capitalized runs.
        advertisers = set(re.findall(r"\b([A-Z][a-zA-Z]{2,})\s+(?:Inc|LLC|Co|Ltd|GmbH|Corp)\b", md))
        return {
            "topic": topic,
            "region": region,
            "advertiser_count_hint": len(advertisers),
            "sample_advertisers": sorted(advertisers)[:25],
        }

    return get_or_fetch("google_ads", f"topic:{topic}:{region}", _fetch)
