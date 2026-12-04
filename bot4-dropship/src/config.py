"""Bot 4 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot4 must import from here so require_bot_id({"bot4"})
fires at import time.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot4"})


# ─── Kill-switches ──────────────────────────────────────────────────────
def listing_live_enabled() -> bool:
    """Gate for any Shopify write that publishes a product publicly."""
    return get_bool("BOT4_LISTING_LIVE", default=False)


def auto_dispatch_enabled() -> bool:
    """Gate for POSTing an order to a supplier without a Telegram tap."""
    return get_bool("BOT4_AUTO_DISPATCH", default=False)


def content_live() -> bool:
    """Gate for writing to bot4_content_queue (and thus for Bot 2 to post
    to @shopominvo accounts). Default False.

    Flip only after:
      * @shopominvo accounts exist on all 8 platforms
      * 5 products listed as drafts with 6-hook renders confirmed
      * anti_pillar shop_mode validated against 20 drafts
    """
    return get_bool("BOT4_CONTENT_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT4_DRY_RUN", default=True)


# ─── Credential presence ────────────────────────────────────────────────
def has_shopify() -> bool:
    return not is_placeholder(get("BOT4_SHOPIFY_ADMIN_TOKEN"))


def has_stripe() -> bool:
    return not is_placeholder(get("BOT4_STRIPE_SECRET_KEY"))


def has_cj() -> bool:
    return not is_placeholder(get("BOT4_CJ_API_KEY"))


def has_printify() -> bool:
    return not is_placeholder(get("BOT4_PRINTIFY_API_KEY"))


def has_zendrop() -> bool:
    return not is_placeholder(get("BOT4_ZENDROP_API_KEY"))


def cj_warehouses() -> dict[str, str]:
    raw = get("BOT4_CJ_WAREHOUSE_IDS", "{}")
    try:
        return json.loads(raw) if raw else {}
    except Exception:  # noqa: BLE001
        return {}


# ─── Tunables ───────────────────────────────────────────────────────────
def max_listings_per_day() -> int:
    return get_int("BOT4_MAX_LISTINGS_PER_DAY", 3)


def min_margin_ratio() -> float:
    try:
        return float(get("BOT4_MIN_MARGIN_RATIO", "3.0"))
    except (TypeError, ValueError):
        return 3.0


def max_ship_eta_days() -> int:
    return get_int("BOT4_MAX_SHIP_ETA_DAYS", 7)


def shopify_store_domain() -> str:
    return get("BOT4_SHOPIFY_STORE_DOMAIN", "shop.ominvo.com") or "shop.ominvo.com"


__all__ = [
    "listing_live_enabled",
    "auto_dispatch_enabled",
    "content_live",
    "dry_run",
    "has_shopify",
    "has_stripe",
    "has_cj",
    "has_printify",
    "has_zendrop",
    "cj_warehouses",
    "max_listings_per_day",
    "min_margin_ratio",
    "max_ship_eta_days",
    "shopify_store_domain",
]
