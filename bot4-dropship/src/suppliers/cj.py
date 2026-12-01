"""CJ Dropshipping client — product search, stock check, order dispatch."""
from __future__ import annotations

from dataclasses import dataclass

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.suppliers.cj")

API = "https://developers.cjdropshipping.com/api2.0/v1"


@dataclass
class CJMatch:
    pid: str
    title: str
    unit_cost: float
    warehouse: str
    stock_qty: int
    ship_eta_days: int


def _headers() -> dict[str, str]:
    key = get("BOT4_CJ_API_KEY") or ""
    return {"CJ-Access-Token": key, "Content-Type": "application/json"}


def search(query: str, *, limit: int = 5) -> list[CJMatch]:
    if is_placeholder(get("BOT4_CJ_API_KEY")):
        return []
    try:
        r = httpx.get(
            f"{API}/product/list",
            params={"productNameEn": query, "pageNum": 1, "pageSize": limit},
            headers=_headers(), timeout=20,
        )
        if r.status_code != 200:
            log.warning("cj search %s: %s", r.status_code, r.text[:200])
            return []
        rows = r.json().get("data", {}).get("list", [])
    except Exception as e:  # noqa: BLE001
        log.warning("cj search failed: %s", e)
        return []
    out: list[CJMatch] = []
    for p in rows:
        out.append(CJMatch(
            pid=str(p.get("pid")), title=p.get("productNameEn", ""),
            unit_cost=float(p.get("sellPrice", 0) or 0),
            warehouse=p.get("variantWareHouse") or p.get("warehouseInfo", [{}])[0].get("areaEn", ""),
            stock_qty=int(p.get("inventory", 0) or 0),
            ship_eta_days=int(p.get("deliveryTime", 7) or 7),
        ))
    return out


def dispatch_order(pid: str, variant: str, address: dict) -> dict:
    """POST an order to CJ. Returns the CJ response JSON."""
    r = httpx.post(
        f"{API}/shopping/order/createOrder",
        headers=_headers(),
        json={"productList": [{"pid": pid, "variantId": variant, "quantity": 1}], "shippingAddress": address},
        timeout=30,
    )
    r.raise_for_status()
    return r.json()
