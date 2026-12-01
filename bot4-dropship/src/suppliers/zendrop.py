"""Zendrop client — free-tier search + dispatch (lightweight stub)."""
from __future__ import annotations

from dataclasses import dataclass

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.suppliers.zendrop")

API = "https://api.zendrop.com/v1"


@dataclass
class ZendropMatch:
    product_id: str
    title: str
    unit_cost: float
    ship_eta_days: int = 8


def _headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {get('BOT4_ZENDROP_API_KEY') or ''}"}


def search(query: str, *, limit: int = 5) -> list[ZendropMatch]:
    if is_placeholder(get("BOT4_ZENDROP_API_KEY")):
        return []
    try:
        r = httpx.get(f"{API}/products", params={"q": query, "limit": limit}, headers=_headers(), timeout=20)
        if r.status_code != 200:
            return []
        rows = r.json().get("products", [])
    except Exception as e:  # noqa: BLE001
        log.warning("zendrop search failed: %s", e)
        return []
    return [
        ZendropMatch(product_id=str(p["id"]), title=p.get("title", ""), unit_cost=float(p.get("cost", 0) or 0))
        for p in rows
    ]
