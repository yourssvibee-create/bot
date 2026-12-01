"""Tiny Firecrawl v1 scrape/extract wrapper. One place to set the API key."""
from __future__ import annotations

from typing import Any, Optional

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from ..config import get
from ..logging import get_logger

log = get_logger("research.firecrawl")

BASE = "https://api.firecrawl.dev"


def _key() -> str:
    return get("FIRECRAWL_API_KEY", required=True)  # type: ignore[return-value]


class _Transient(Exception):
    """5xx / network error — worth retrying."""


def _call(path: str, payload: dict[str, Any], *, timeout_s: int) -> dict[str, Any]:
    headers = {"Authorization": f"Bearer {_key()}"}
    try:
        r = httpx.post(f"{BASE}{path}", json=payload, headers=headers, timeout=timeout_s)
    except (httpx.TimeoutException, httpx.NetworkError) as e:
        raise _Transient(str(e))
    if r.status_code >= 500:
        raise _Transient(f"{r.status_code} {r.text[:200]}")
    if r.status_code >= 400:
        # Permanent failure (bad url, unsupported third-party site, invalid payload).
        # Return {} instead of retrying — tenacity would just waste credits.
        log.info("firecrawl.%s status=%s url=%s body=%s",
                 path.strip("/").replace("/", "."), r.status_code,
                 payload.get("url") or payload.get("query"), r.text[:200])
        return {}
    return r.json()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1.5, min=2, max=20),
       retry=retry_if_exception_type(_Transient))
def scrape(url: str, *, formats: Optional[list[str]] = None, timeout_s: int = 60) -> dict[str, Any]:
    return _call("/v1/scrape", {"url": url, "formats": formats or ["markdown"]}, timeout_s=timeout_s)


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1.5, min=2, max=20),
       retry=retry_if_exception_type(_Transient))
def search(query: str, *, limit: int = 20, timeout_s: int = 60) -> dict[str, Any]:
    return _call("/v1/search", {"query": query, "limit": limit}, timeout_s=timeout_s)
