"""AliExpress Choice fallback — slow, last-resort."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class AliExpressMatch:
    product_id: str
    title: str
    unit_cost: float
    ship_eta_days: int = 18


def search(query: str, *, limit: int = 5) -> list[AliExpressMatch]:
    # Public endpoint has no auth; actual search is scraped at discovery
    # stage. This stub is intentionally thin — AliExpress is last-resort.
    return []
