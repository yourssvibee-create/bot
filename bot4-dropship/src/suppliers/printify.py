"""Printify POD client — search + dispatch."""
from __future__ import annotations

from dataclasses import dataclass

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.suppliers.printify")

API = "https://api.printify.com/v1"


@dataclass
class PrintifyMatch:
    product_id: str
    title: str
    unit_cost: float
    ship_eta_days: int = 5


def _headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {get('BOT4_PRINTIFY_API_KEY') or ''}", "Content-Type": "application/json"}


def search(query: str, *, limit: int = 5) -> list[PrintifyMatch]:
    shop = get("BOT4_PRINTIFY_SHOP_ID")
    if is_placeholder(get("BOT4_PRINTIFY_API_KEY")) or is_placeholder(shop):
        return []
    try:
        r = httpx.get(f"{API}/shops/{shop}/products.json", headers=_headers(), timeout=20)
        if r.status_code != 200:
            return []
        rows = [p for p in r.json().get("data", []) if query.lower() in p.get("title", "").lower()]
    except Exception as e:  # noqa: BLE001
        log.warning("printify search failed: %s", e)
        return []
    return [
        PrintifyMatch(product_id=str(p["id"]), title=p["title"], unit_cost=float(p.get("price", 0) or 0))
        for p in rows[:limit]
    ]
