"""Gumroad API client.

Create product + upload cover + upload PDF/ZIP + set price. Gated by
`BOT3_LISTING_LIVE`.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot3.publish.gumroad")

API = "https://api.gumroad.com/v2"


@dataclass
class GumroadResult:
    product_id: str
    url: str


def _params() -> dict[str, str]:
    return {"access_token": get("BOT3_GUMROAD_API_KEY") or ""}


def publish(title: str, description: str, price: float, cover: Path | None, download: Path | None) -> GumroadResult:
    if not _cfg.listing_live_enabled() or is_placeholder(get("BOT3_GUMROAD_API_KEY")):
        log.info("[DRY] gumroad publish %s $%.2f", title[:60], price)
        return GumroadResult(product_id="DRY_RUN", url="https://dry.invalid/gumroad")
    r = httpx.post(
        f"{API}/products",
        data={**_params(), "name": title, "price": int(price * 100), "description": description},
        timeout=30,
    )
    r.raise_for_status()
    data = r.json().get("product") or {}
    pid = str(data.get("id", ""))
    url = data.get("short_url") or ""
    if cover and cover.exists():
        with cover.open("rb") as fh:
            httpx.put(
                f"{API}/products/{pid}/variants",
                data={**_params()}, files={"preview": fh}, timeout=60,
            )
    if download and download.exists():
        with download.open("rb") as fh:
            httpx.post(
                f"{API}/products/{pid}/files",
                data={**_params()}, files={"file": fh}, timeout=120,
            )
    log.info("gumroad listed id=%s url=%s", pid, url)
    return GumroadResult(product_id=pid, url=url)
