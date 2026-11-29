"""For an approved category, pull top-10 Fiverr gigs and extract winning
patterns (title length, price tiers, package shape) for the gig builder.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from .cache import get_or_fetch
from .firecrawl_client import scrape

_TITLE_RE = re.compile(r"^#\s+(I will .+)$", re.M | re.I)
_PRICE_RE = re.compile(r"\$(\d{2,4})(?:\.\d+)?")


def top_gigs(query: str, *, top_n: int = 10) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = f"https://www.fiverr.com/search/gigs?query={quote(query)}&page=1"
        resp = scrape(url, formats=["markdown", "links"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        titles = _TITLE_RE.findall(md)[:top_n * 2]
        prices = [int(p) for p in _PRICE_RE.findall(md)]
        # Median + 20th/80th percentile — the "pricing corridor" we want to land inside.
        prices.sort()
        n = len(prices)
        if n == 0:
            corridor = {"p20": 0, "median": 0, "p80": 0}
        else:
            corridor = {
                "p20": prices[max(0, int(n * 0.2) - 1)],
                "median": prices[n // 2],
                "p80": prices[min(n - 1, int(n * 0.8))],
            }
        return {
            "query": query,
            "winning_titles": titles[:top_n],
            "price_corridor": corridor,
            "price_samples": prices[: top_n * 3],
        }

    return get_or_fetch("fiverr", f"top:{query}", _fetch)
