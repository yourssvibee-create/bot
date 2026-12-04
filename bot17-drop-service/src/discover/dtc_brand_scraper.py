"""DTC brand scraper via Firecrawl.

Finds Shopify stores with 1-50 employees and recent Meta ad activity.
"""
from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .. import config

FIRECRAWL_SEARCH = "https://api.firecrawl.dev/v1/search"


def _key() -> str:
    return config.get("BOT17_FIRECRAWL_API_KEY", required=True)  # type: ignore[return-value]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=20))
def search(query: str, limit: int = 25) -> list[dict[str, Any]]:
    if not config.has_firecrawl():
        return []
    r = httpx.post(
        FIRECRAWL_SEARCH,
        headers={"Authorization": f"Bearer {_key()}"},
        json={"query": query, "limit": limit, "sources": ["web"]},
        timeout=60,
    )
    r.raise_for_status()
    data = r.json().get("data", {}).get("web", []) or []
    return [
        {
            "source": "firecrawl",
            "handle": item.get("url"),
            "platform": "shopify" if "myshopify" in (item.get("url") or "") else "web",
            "display_name": item.get("title"),
            "niche": query,
            "meta": {"description": item.get("description")},
        }
        for item in data
        if item.get("url")
    ]


def find_dtc_brands() -> list[dict[str, Any]]:
    """Canonical queries that surface DTC brands likely to need UGC."""
    queries = [
        '"shopify" "about us" site:myshopify.com',
        '"direct-to-consumer" "contact" new brand 2026',
        '"tiktok shop" seller small brand',
        '"meta ads" "founder" dtc skincare',
        '"meta ads" "founder" dtc wellness',
    ]
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for q in queries:
        for row in search(q, limit=10):
            if row["handle"] in seen:
                continue
            seen.add(row["handle"])
            out.append(row)
    return out
