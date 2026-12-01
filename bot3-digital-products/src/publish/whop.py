"""Whop API client — product + content pass create."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot3.publish.whop")

API = "https://api.whop.com/v5"


@dataclass
class WhopResult:
    product_id: str
    url: str


def _headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {get('BOT3_WHOP_API_KEY') or ''}", "Content-Type": "application/json"}


def publish(title: str, description: str, price: float, download: Path | None) -> WhopResult:
    if not _cfg.listing_live_enabled() or is_placeholder(get("BOT3_WHOP_API_KEY")):
        log.info("[DRY] whop publish %s $%.2f", title[:60], price)
        return WhopResult(product_id="DRY_RUN", url="https://dry.invalid/whop")
    payload = {
        "title": title, "description": description,
        "plans": [{"base_currency": "usd", "initial_price": price, "plan_type": "one_time"}],
    }
    r = httpx.post(f"{API}/products", headers=_headers(), json=payload, timeout=30)
    r.raise_for_status()
    data = r.json()
    pid = str(data.get("id", ""))
    url = f"https://whop.com/{data.get('route') or pid}"
    log.info("whop listed id=%s url=%s", pid, url)
    return WhopResult(product_id=pid, url=url)
