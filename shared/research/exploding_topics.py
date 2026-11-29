"""explodingtopics.com free-tier category scrape via Firecrawl."""
from __future__ import annotations

import re
from typing import Any

from .cache import get_or_fetch
from .firecrawl_client import scrape


def scrape_category(category_slug: str) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = f"https://explodingtopics.com/topics/{category_slug}"
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        # Growth lines look like "+2,450%" or "400%".
        growths = re.findall(r"\+?([\d,]+)%", md)
        growth_vals = [int(g.replace(",", "")) for g in growths if g.replace(",", "").isdigit()][:30]
        return {
            "category": category_slug,
            "growth_samples_pct": growth_vals,
            "max_growth_pct": max(growth_vals) if growth_vals else 0,
        }

    return get_or_fetch("exploding_topics", f"cat:{category_slug}", _fetch)
