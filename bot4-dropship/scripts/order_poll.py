"""Poll Shopify for new orders (fallback when webhooks are flaky).

Reconciles Stripe + Shopify state, writes new orders to bot4_orders,
fires Telegram cards via the shared webhook handler.
"""
from __future__ import annotations

import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config as _cfg  # noqa: F401
from shared.config import get, is_placeholder
from shared.logging import get_logger
from src.orders.webhook import handle_shopify_order

log = get_logger("bot4.order_poll")


def main() -> int:
    if is_placeholder(get("BOT4_SHOPIFY_ADMIN_TOKEN")):
        log.info("no shopify token; skipping")
        return 0
    import httpx

    since = (datetime.now(timezone.utc) - timedelta(minutes=10)).isoformat()
    url = f"https://{_cfg.shopify_store_domain()}/admin/api/2024-10/orders.json"
    r = httpx.get(
        url,
        params={"created_at_min": since, "status": "any", "limit": 50},
        headers={"X-Shopify-Access-Token": get("BOT4_SHOPIFY_ADMIN_TOKEN") or ""},
        timeout=20,
    )
    if r.status_code != 200:
        log.warning("shopify orders %s: %s", r.status_code, r.text[:200])
        return 1
    seen = 0
    for o in r.json().get("orders", []):
        if handle_shopify_order(o):
            seen += 1
    log.info("order_poll new=%d", seen)
    return 0


if __name__ == "__main__":
    sys.exit(main())
