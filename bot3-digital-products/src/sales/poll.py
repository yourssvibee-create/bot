"""Sales poller — fetch recent sales per marketplace, upsert bot3_sales.

Runs every 30 min via GHA. Each marketplace API is stub-safe: missing
key → skip with a log line.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import httpx

from shared.config import get, is_placeholder
from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot3.sales")


def _poll_gumroad(listing_id: str, external_product_id: str) -> int:
    if is_placeholder(get("BOT3_GUMROAD_API_KEY")):
        return 0
    try:
        r = httpx.get(
            "https://api.gumroad.com/v2/sales",
            params={
                "access_token": get("BOT3_GUMROAD_API_KEY") or "",
                "product_id": external_product_id,
                "after": (datetime.now(timezone.utc) - timedelta(hours=2)).isoformat(),
            },
            timeout=20,
        )
        sales = r.json().get("sales", []) if r.status_code == 200 else []
    except Exception as e:  # noqa: BLE001
        log.warning("gumroad sales fetch failed: %s", e)
        return 0
    count = 0
    for s in sales:
        try:
            execute(
                """
                INSERT INTO bot3_sales (listing_id, marketplace, external_sale_id, buyer_email, amount_usd)
                VALUES (%s, 'gumroad', %s, %s, %s)
                ON CONFLICT (external_sale_id) DO NOTHING
                """,
                (listing_id, str(s.get("id")), s.get("email"), float(s.get("price", 0)) / 100.0),
            )
            count += 1
        except Exception as e:  # noqa: BLE001
            log.warning("insert sale failed: %s", e)
    return count


def poll_all() -> int:
    rows = fetch_all(
        """
        SELECT id, marketplace, external_product_id FROM bot3_listings
        WHERE status = 'live' AND external_product_id IS NOT NULL
        """
    )
    total = 0
    for r in rows:
        if r["marketplace"] == "gumroad":
            total += _poll_gumroad(str(r["id"]), r["external_product_id"])
        # whop + lemonsqueezy wired at Dec 9 cutover; same pattern.
    log.info("sales poll new=%d", total)
    return total
