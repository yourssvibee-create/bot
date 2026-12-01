"""Shopify Admin API 2024-10 client.

Creates/updates products, variants, and collections. Gated by
`BOT4_LISTING_LIVE` — otherwise logs the intended payload and marks the
product as `approved` (dry-run) without hitting Shopify.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot4.listing.shopify")

API_VERSION = "2024-10"


@dataclass
class ShopifyResult:
    product_id: str
    handle: str
    url: str


def _base() -> str:
    domain = _cfg.shopify_store_domain()
    return f"https://{domain}/admin/api/{API_VERSION}"


def _headers() -> dict[str, str]:
    return {
        "X-Shopify-Access-Token": get("BOT4_SHOPIFY_ADMIN_TOKEN") or "",
        "Content-Type": "application/json",
    }


@retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1.5, min=1, max=10))
def _post(path: str, payload: dict) -> dict:
    r = httpx.post(f"{_base()}{path}", headers=_headers(), json=payload, timeout=30)
    if r.status_code >= 400:
        raise RuntimeError(f"shopify {path} {r.status_code}: {r.text[:300]}")
    return r.json()


def publish_product(
    title: str,
    description_html: str,
    price: float,
    images: list[str],
    *,
    vendor: str = "Ominvo",
    product_type: str = "General",
) -> ShopifyResult:
    if not _cfg.listing_live_enabled() or is_placeholder(get("BOT4_SHOPIFY_ADMIN_TOKEN")):
        log.info("[DRY] shopify publish title=%r price=%.2f images=%d", title[:60], price, len(images))
        return ShopifyResult(product_id="DRY_RUN", handle="dry-run", url="https://dry.invalid/dry-run")

    payload = {
        "product": {
            "title": title,
            "body_html": description_html,
            "vendor": vendor,
            "product_type": product_type,
            "status": "active",
            "images": [{"src": src} for src in images],
            "variants": [{"price": f"{price:.2f}", "inventory_management": "shopify", "inventory_quantity": 999}],
        }
    }
    data = _post("/products.json", payload).get("product", {})
    pid = str(data.get("id"))
    handle = str(data.get("handle"))
    url = f"https://{_cfg.shopify_store_domain()}/products/{handle}"
    log.info("shopify listed id=%s handle=%s", pid, handle)
    return ShopifyResult(product_id=pid, handle=handle, url=url)


def retrieve_product(product_id: str) -> dict[str, Any] | None:
    if is_placeholder(get("BOT4_SHOPIFY_ADMIN_TOKEN")):
        return None
    r = httpx.get(f"{_base()}/products/{product_id}.json", headers=_headers(), timeout=20)
    return r.json().get("product") if r.status_code == 200 else None
