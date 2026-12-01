"""For an approved category, pull top Fiverr gigs and extract winning
patterns (title length, price tiers, package shape, tags, description
excerpts) for the gig builder to use as inspiration context.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from .cache import get_or_fetch
from .firecrawl_client import scrape

_TITLE_RE = re.compile(r"^#\s+(I will .+)$", re.M | re.I)
_PRICE_RE = re.compile(r"\$(\d{2,4})(?:\.\d+)?")
# Fiverr search-result cards expose tags as "· tag · tag · tag" trailers.
_TAG_RE = re.compile(r"·\s+([a-z][a-z0-9\s-]{2,25})", re.I)
# Short benefit lines that tend to prefix gig descriptions in the search card.
_DESC_RE = re.compile(r"^>?\s*([A-Z][^.\n]{30,180}[.!?])\s*$", re.M)


def top_gigs(query: str, *, top_n: int = 10) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = f"https://www.fiverr.com/search/gigs?query={quote(query)}&page=1"
        resp = scrape(url, formats=["markdown", "links"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""

        titles = _TITLE_RE.findall(md)[: top_n * 2]
        prices = [int(p) for p in _PRICE_RE.findall(md)]
        raw_tags = [t.strip().lower() for t in _TAG_RE.findall(md)]
        # Dedupe tags, drop boilerplate noise.
        _boilerplate = {"starting at", "5 day delivery", "1 day delivery",
                        "top rated", "pro", "level 2", "level 1", "new seller"}
        tags: list[str] = []
        seen_tags: set[str] = set()
        for t in raw_tags:
            if t in _boilerplate or len(t) < 3:
                continue
            if t in seen_tags:
                continue
            seen_tags.add(t)
            tags.append(t)
        descs = [d.strip() for d in _DESC_RE.findall(md)][: top_n]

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
            "winning_tags": tags[: top_n * 2],
            "description_samples": descs,
            "price_corridor": corridor,
            "price_samples": prices[: top_n * 3],
        }

    return get_or_fetch("fiverr", f"top:{query}", _fetch)
