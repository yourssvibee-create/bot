"""Thin Printify REST client. One HTTPX session, rate-limited, retried.

Endpoints used:
  POST   /uploads/images.json            — upload artwork
  POST   /shops/{shop_id}/products.json  — create product
  POST   /shops/{shop_id}/orders.json    — dispatch an order
  GET    /shops/{shop_id}/orders/{id}.json — status + tracking
"""
from __future__ import annotations

import base64
import os
from pathlib import Path
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from shared.logging import get_logger
from shared.resilience.rate_limiter import limit

from src.config import PRINTIFY_BASE

log = get_logger("bot13.printify")

_SHOP = lambda: os.environ["BOT13_PRINTIFY_SHOP_ID"]


def _client() -> httpx.Client:
    key = os.environ["BOT13_PRINTIFY_API_KEY"]
    return httpx.Client(
        base_url=PRINTIFY_BASE,
        headers={"Authorization": f"Bearer {key}", "User-Agent": "ominvo-bot13/0.1"},
        timeout=60.0,
    )


@retry(stop=stop_after_attempt(4), wait=wait_exponential(2, 4, 60),
       retry=retry_if_exception_type(httpx.HTTPError))
@limit(bucket="printify", calls=1, per_seconds=5)
def upload_image(image_path: Path) -> str:
    data = base64.b64encode(image_path.read_bytes()).decode("ascii")
    with _client() as c:
        r = c.post("/uploads/images.json", json={"file_name": image_path.name, "contents": data})
        r.raise_for_status()
        return r.json()["id"]


@retry(stop=stop_after_attempt(4), wait=wait_exponential(2, 4, 60),
       retry=retry_if_exception_type(httpx.HTTPError))
@limit(bucket="printify", calls=1, per_seconds=5)
def create_product(payload: dict[str, Any]) -> dict[str, Any]:
    with _client() as c:
        r = c.post(f"/shops/{_SHOP()}/products.json", json=payload)
        r.raise_for_status()
        return r.json()


@retry(stop=stop_after_attempt(4), wait=wait_exponential(2, 4, 60),
       retry=retry_if_exception_type(httpx.HTTPError))
def publish_product(product_id: str) -> None:
    with _client() as c:
        r = c.post(
            f"/shops/{_SHOP()}/products/{product_id}/publish.json",
            json={"title": True, "description": True, "images": True,
                  "variants": True, "tags": True, "key_features": True,
                  "shipping_template": True},
        )
        r.raise_for_status()


@retry(stop=stop_after_attempt(4), wait=wait_exponential(2, 4, 60),
       retry=retry_if_exception_type(httpx.HTTPError))
def dispatch_order(payload: dict[str, Any]) -> dict[str, Any]:
    with _client() as c:
        r = c.post(f"/shops/{_SHOP()}/orders.json", json=payload)
        r.raise_for_status()
        return r.json()


def get_order(printify_order_id: str) -> dict[str, Any]:
    with _client() as c:
        r = c.get(f"/shops/{_SHOP()}/orders/{printify_order_id}.json")
        r.raise_for_status()
        return r.json()
