"""Bot 13 settings. All runtime code in bot13 imports from here so
require_bot_id({"bot13"}) fires once at process start.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot13"})


# ─── Kill-switches ───────────────────────────────────────────────────
def listing_live() -> bool:
    """Gate on any public Etsy listing write."""
    return get_bool("BOT13_LISTING_LIVE", default=False)


def social_live() -> bool:
    return get_bool("BOT13_SOCIAL_LIVE", default=False)


def auto_approve() -> bool:
    return get_bool("BOT13_AUTO_APPROVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT13_DRY_RUN", default=True)


# ─── Credential presence ─────────────────────────────────────────────
def has_etsy_creds() -> bool:
    return not (
        is_placeholder(get("BOT13_ETSY_ACCESS_TOKEN"))
        or is_placeholder(get("BOT13_ETSY_SHOP_ID"))
    )


def has_printify_creds() -> bool:
    return not (
        is_placeholder(get("BOT13_PRINTIFY_API_KEY"))
        or is_placeholder(get("BOT13_PRINTIFY_SHOP_ID"))
    )


def has_pinterest_creds() -> bool:
    return not is_placeholder(get("BOT13_PINTEREST_ACCESS_TOKEN"))


def has_instagram_creds() -> bool:
    return not (
        is_placeholder(get("BOT13_INSTAGRAM_ACCESS_TOKEN"))
        or is_placeholder(get("BOT13_INSTAGRAM_ACCOUNT_ID"))
    )


def has_tiktok_creds() -> bool:
    return not is_placeholder(get("BOT13_TIKTOK_ACCESS_TOKEN"))


def has_facebook_creds() -> bool:
    return not (
        is_placeholder(get("BOT13_FACEBOOK_PAGE_ACCESS_TOKEN"))
        or is_placeholder(get("BOT13_FACEBOOK_PAGE_ID"))
    )


def has_twitter_creds() -> bool:
    return not is_placeholder(get("BOT13_TWITTER_BEARER_TOKEN"))


# ─── Tunables ────────────────────────────────────────────────────────
def designs_per_run() -> int:
    return get_int("BOT13_DESIGNS_PER_RUN", 60)


def listings_per_hour() -> int:
    return get_int("BOT13_LISTINGS_PER_HOUR", 10)


def trust_score_threshold() -> int:
    return get_int("BOT13_TRUST_SCORE_THRESHOLD", 85)


def price_range_usd() -> tuple[int, int]:
    return get_int("BOT13_PRICE_FLOOR_USD", 18), get_int("BOT13_PRICE_CEILING_USD", 35)


# ─── Endpoints ───────────────────────────────────────────────────────
ETSY_BASE = "https://openapi.etsy.com/v3"
PRINTIFY_BASE = "https://api.printify.com/v1"
