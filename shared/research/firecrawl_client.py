"""Tiny Firecrawl v1 scrape/extract wrapper. One place to set the API key."""
from __future__ import annotations

from typing import Any, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from ..config import get
from ..logging import get_logger

log = get_logger("research.firecrawl")

BASE = "https://api.firecrawl.dev"


def _key() -> str:
    return get("FIRECRAWL_API_KEY", required=True)  # type: ignore[return-value]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1.5, min=2, max=20))
def scrape(url: str, *, formats: Optional[list[str]] = None, timeout_s: int = 60) -> dict[str, Any]:
    payload = {"url": url, "formats": formats or ["markdown"]}
    headers = {"Authorization": f"Bearer {_key()}"}
    r = httpx.post(f"{BASE}/v1/scrape", json=payload, headers=headers, timeout=timeout_s)
    if r.status_code >= 400:
        log.warning("firecrawl.scrape.http status=%s url=%s body=%s", r.status_code, url, r.text[:300])
    r.raise_for_status()
    return r.json()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1.5, min=2, max=20))
def search(query: str, *, limit: int = 20, timeout_s: int = 60) -> dict[str, Any]:
    payload = {"query": query, "limit": limit}
    headers = {"Authorization": f"Bearer {_key()}"}
    r = httpx.post(f"{BASE}/v1/search", json=payload, headers=headers, timeout=timeout_s)
    if r.status_code >= 400:
        log.warning("firecrawl.search.http status=%s q=%s body=%s", r.status_code, query, r.text[:300])
    r.raise_for_status()
    return r.json()
