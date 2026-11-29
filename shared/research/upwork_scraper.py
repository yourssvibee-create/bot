"""Scrape upwork.com/nx/search/jobs for the strongest live demand signal.
Number of active job postings + budget distribution keyword density.
"""
from __future__ import annotations

import re
from typing import Any
from urllib.parse import quote

from .cache import get_or_fetch
from .firecrawl_client import scrape


def scrape_demand(query: str, *, limit: int = 30) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        url = f"https://www.upwork.com/nx/search/jobs/?q={quote(query)}&sort=recency"
        resp = scrape(url, formats=["markdown"])
        md = ((resp or {}).get("data") or {}).get("markdown", "") or ""
        # Active job count: upwork prints "Showing X jobs" near the top.
        count_m = re.search(r"([\d,]{2,7})\s+jobs", md, re.I)
        count = int(count_m.group(1).replace(",", "")) if count_m else 0
        budgets = re.findall(r"\$([\d,]{2,7})", md)
        budget_vals = [int(b.replace(",", "")) for b in budgets[:limit] if b.replace(",", "").isdigit()]
        return {
            "query": query,
            "active_jobs_hint": count,
            "budget_samples": budget_vals,
            "demand_score": _demand_score(count),
        }

    return get_or_fetch("upwork", f"demand:{query}", _fetch)


def _demand_score(count: int) -> float:
    """500+ active jobs = strong (1.0); 50 = okay (0.4); 0 = dead."""
    if count <= 0:
        return 0.0
    return min(1.0, count / 500.0)
