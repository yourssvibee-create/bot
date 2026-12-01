"""Bot 3 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot3 must import from here so require_bot_id({"bot3"})
fires at import time.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot3"})


# ─── Kill-switches ──────────────────────────────────────────────────────
def listing_live_enabled() -> bool:
    """Gate for any marketplace write that publishes a product publicly."""
    return get_bool("BOT3_LISTING_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT3_DRY_RUN", default=True)


# ─── Credential presence ────────────────────────────────────────────────
def has_gumroad() -> bool:
    return not is_placeholder(get("BOT3_GUMROAD_API_KEY"))


def has_whop() -> bool:
    return not is_placeholder(get("BOT3_WHOP_API_KEY"))


def has_lemonsqueezy() -> bool:
    return not is_placeholder(get("BOT3_LEMONSQUEEZY_API_KEY"))


def has_f5bot_imap() -> bool:
    return not (
        is_placeholder(get("BOT3_F5BOT_IMAP_USER"))
        or is_placeholder(get("BOT3_F5BOT_IMAP_PASS"))
    )


def lemonsqueezy_store_id() -> str | None:
    v = get("BOT3_LEMONSQUEEZY_STORE_ID")
    return None if is_placeholder(v) else v


# ─── Tunables ───────────────────────────────────────────────────────────
def max_listings_per_day() -> int:
    return get_int("BOT3_MAX_LISTINGS_PER_DAY", 2)


def min_price_usd() -> int:
    return get_int("BOT3_MIN_PRICE_USD", 9)


def max_price_usd() -> int:
    return get_int("BOT3_MAX_PRICE_USD", 49)


def duplicate_window_days() -> int:
    return get_int("BOT3_DUPLICATE_WINDOW_DAYS", 30)


__all__ = [
    "listing_live_enabled", "dry_run",
    "has_gumroad", "has_whop", "has_lemonsqueezy", "has_f5bot_imap",
    "lemonsqueezy_store_id",
    "max_listings_per_day", "min_price_usd", "max_price_usd", "duplicate_window_days",
]
