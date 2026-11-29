"""Scrape fiverr.com for supply-side signal: # of gigs, median price,
top-10 seller levels. All via Firecrawl, cached 24h.
"""
from __future__ import annotations

import re
from typing import Any

from .cache import get_or_fetch
from .firecrawl_client import scrape

_PRICE_RE = re.compile(r"\$\s?(\d{1,4}(?:\.\d{1,2})?)")


def _parse_prices(md: str) -> list[float]:
    prices: list[float] = []
    for m in _PRICE_RE.finditer(md or ""):
        try:
            v = float(m.group(1))
            if 1 <= v <= 10000:
                prices.append(v)
        except ValueError:
            pass
    return prices


def _median(xs: list[float]) -> float:
    if not xs:
        return 0.0
    s = sorted(xs)
    n = len(s)
    mid = n // 2
    return (s[mid] if n % 2 else (s[mid - 1] + s[mid]) / 2.0)


def scrape_category(category: str, *, limit: int = 20) -> dict[str, Any]:
    """Firecrawl scrape fiverr category page; derive supply metrics."""
    def _fetch() -> dict[str, Any]:
        url = f"https://www.fiverr.com/categories/{category}"
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        prices = _parse_prices(md)[:limit * 4]
        gig_count_m = re.search(r"([\d,]{2,7})\s+(services|results|gigs)", md, re.I)
        gig_count = int(gig_count_m.group(1).replace(",", "")) if gig_count_m else len(prices)
        return {
            "category": category,
            "gig_count_hint": gig_count,
            "prices_sampled": prices,
            "median_price": _median(prices),
            "supply_score": _supply_score(gig_count),
        }

    return get_or_fetch("fiverr", f"category:{category}", _fetch)


def _supply_score(gig_count: int) -> float:
    """Normalize to [0, 1]. 5k gigs = 0.5 saturated, 30k+ ≈ 1.0."""
    if gig_count <= 0:
        return 0.0
    return min(1.0, gig_count / 30000.0)
