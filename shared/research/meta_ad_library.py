"""Meta Ad Library via the free Graph API /ads_archive endpoint.

Requires BOT11_META_APP_TOKEN (a free Facebook developer app token).
Returns the number of active ads for the search term — ad presence is a
willingness-to-pay proof for the category.
"""
from __future__ import annotations

from typing import Any

import httpx

from ..config import get
from ..logging import get_logger
from .cache import get_or_fetch

log = get_logger("research.meta_ads")


def scrape(term: str, *, countries: tuple[str, ...] = ("US",), limit: int = 50) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        token = get("BOT11_META_APP_TOKEN")
        if not token or token.startswith("TODO_"):
            log.info("meta_ads.not_configured term=%s", term)
            return {"term": term, "active_ads": 0, "ad_spend_score": 0.0, "note": "no_token"}
        url = "https://graph.facebook.com/v19.0/ads_archive"
        params = {
            "search_terms": term,
            "ad_reached_countries": list(countries),
            "ad_active_status": "ACTIVE",
            "limit": limit,
            "access_token": token,
        }
        try:
            r = httpx.get(url, params=params, timeout=20)
            r.raise_for_status()
            data = r.json().get("data", [])
            return {
                "term": term,
                "active_ads": len(data),
                "ad_spend_score": _spend_score(len(data)),
            }
        except Exception as e:
            log.warning("meta_ads.fetch_failed term=%s err=%s", term, e)
            return {"term": term, "active_ads": 0, "ad_spend_score": 0.0, "error": str(e)}

    return get_or_fetch("meta_ads", f"term:{term}:{','.join(countries)}", _fetch)


def _spend_score(n: int) -> float:
    """100+ active ads in the term's space = strong (1.0); 10 = marginal."""
    return min(1.0, n / 100.0) if n > 0 else 0.0
