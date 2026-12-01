"""Lemon Squeezy API client."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot3.publish.lemon")

API = "https://api.lemonsqueezy.com/v1"


@dataclass
class LemonResult:
    product_id: str
    url: str


def _headers() -> dict[str, str]:
    return {
        "Authorization": f"Bearer {get('BOT3_LEMONSQUEEZY_API_KEY') or ''}",
        "Accept": "application/vnd.api+json",
        "Content-Type": "application/vnd.api+json",
    }


def publish(title: str, description: str, price: float) -> LemonResult:
    store_id = _cfg.lemonsqueezy_store_id()
    if not _cfg.listing_live_enabled() or is_placeholder(get("BOT3_LEMONSQUEEZY_API_KEY")) or not store_id:
        log.info("[DRY] lemonsqueezy publish %s $%.2f", title[:60], price)
        return LemonResult(product_id="DRY_RUN", url="https://dry.invalid/lemon")
    payload = {
        "data": {
            "type": "products",
            "attributes": {"name": title, "description": description, "status": "published"},
            "relationships": {"store": {"data": {"type": "stores", "id": store_id}}},
        }
    }
    r = httpx.post(f"{API}/products", headers=_headers(), json=payload, timeout=30)
    r.raise_for_status()
    data = r.json().get("data") or {}
    pid = str(data.get("id", ""))
    url = (data.get("attributes") or {}).get("buy_now_url") or ""
    log.info("lemonsqueezy listed id=%s url=%s", pid, url)
    return LemonResult(product_id=pid, url=url)
