"""Etsy OpenAPI v3 client. OAuth2 refresh built in.

Endpoints used:
  POST /application/shops/{shop_id}/listings       — create draft
  PUT  /application/listings/{id}                  — publish / update
  GET  /application/shops/{shop_id}/receipts       — new orders
  GET  /application/listings/{id}/stats            — views/favorites/sales
"""
from __future__ import annotations

import os
import time
from typing import Any

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from shared.logging import get_logger
from shared.resilience.rate_limiter import limit

from src.config import ETSY_BASE

log = get_logger("bot13.etsy")

_SHOP = lambda: os.environ["BOT13_ETSY_SHOP_ID"]
_CLIENT_ID = lambda: os.environ["BOT13_ETSY_CLIENT_ID"]

_TOKEN: dict[str, Any] = {"access": None, "refresh": None, "exp": 0}


def _bootstrap_tokens() -> None:
    if _TOKEN["access"] is None:
        _TOKEN["access"] = os.environ["BOT13_ETSY_ACCESS_TOKEN"]
        _TOKEN["refresh"] = os.environ["BOT13_ETSY_REFRESH_TOKEN"]
        _TOKEN["exp"] = time.time() + 3300  # ~55m default


def _refresh_if_needed() -> None:
    _bootstrap_tokens()
    if time.time() < _TOKEN["exp"] - 60:
        return
    r = httpx.post(
        "https://api.etsy.com/v3/public/oauth/token",
        data={"grant_type": "refresh_token",
              "client_id": _CLIENT_ID(),
              "refresh_token": _TOKEN["refresh"]},
        timeout=30.0,
    )
    r.raise_for_status()
    data = r.json()
    _TOKEN["access"] = data["access_token"]
    _TOKEN["refresh"] = data.get("refresh_token", _TOKEN["refresh"])
    _TOKEN["exp"] = time.time() + data.get("expires_in", 3600)
    log.info("etsy token refreshed")


def _client() -> httpx.Client:
    _refresh_if_needed()
    return httpx.Client(
        base_url=ETSY_BASE,
        headers={"Authorization": f"Bearer {_TOKEN['access']}",
                 "x-api-key": _CLIENT_ID(),
                 "User-Agent": "ominvo-bot13/0.1"},
        timeout=60.0,
    )


@retry(stop=stop_after_attempt(4), wait=wait_exponential(2, 4, 60),
       retry=retry_if_exception_type(httpx.HTTPError))
@limit(bucket="etsy_listings", calls=10, per_seconds=3600)
def create_listing(payload: dict[str, Any]) -> dict[str, Any]:
    with _client() as c:
        r = c.post(f"/application/shops/{_SHOP()}/listings", data=payload)
        r.raise_for_status()
        return r.json()


@retry(stop=stop_after_attempt(4), wait=wait_exponential(2, 4, 60),
       retry=retry_if_exception_type(httpx.HTTPError))
def publish_listing(listing_id: int) -> None:
    with _client() as c:
        r = c.put(f"/application/listings/{listing_id}",
                  data={"state": "active"})
        r.raise_for_status()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(2, 4, 30))
def list_recent_receipts(since_epoch: int) -> list[dict[str, Any]]:
    with _client() as c:
        r = c.get(f"/application/shops/{_SHOP()}/receipts",
                  params={"min_created": since_epoch, "limit": 100})
        r.raise_for_status()
        return r.json().get("results", [])


@retry(stop=stop_after_attempt(3), wait=wait_exponential(2, 4, 30))
def listing_stats(listing_id: int) -> dict[str, Any]:
    with _client() as c:
        r = c.get(f"/application/listings/{listing_id}")
        r.raise_for_status()
        return r.json()
