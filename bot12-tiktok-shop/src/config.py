"""Bot 16 settings. Fires require_bot_id({"bot12"}) on import."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot12"})


# ─── Kill-switches ───────────────────────────────────────────────────────
def posting_live() -> bool:
    """Gate on every outbound post. False by default."""
    return get_bool("BOT12_POSTING_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT12_DRY_RUN", default=True)


# ─── Credential presence checks ──────────────────────────────────────────
def has_tts_api() -> bool:
    return not (
        is_placeholder(get("BOT12_TTS_AFFILIATE_TOKEN"))
        or is_placeholder(get("BOT12_TTS_AFFILIATE_SHOP_ID"))
    )


def has_firecrawl() -> bool:
    return not is_placeholder(get("FIRECRAWL_API_KEY"))


def markets() -> list[str]:
    raw = get("BOT12_MARKETS", default="us,ca,uk,au,nz") or "us"
    return [m.strip().lower() for m in raw.split(",") if m.strip()]


# ─── Tunables ────────────────────────────────────────────────────────────
def daily_product_limit() -> int:
    return get_int("BOT12_DAILY_PRODUCT_LIMIT", 5)


def min_score_threshold() -> int:
    return get_int("BOT12_MIN_SCORE_THRESHOLD", 70)


def min_commission_absolute() -> float:
    raw = get("BOT12_MIN_COMMISSION_ABSOLUTE")
    try:
        return float(raw) if raw else 0.50
    except (TypeError, ValueError):
        return 0.50


def videos_per_product() -> int:
    return get_int("BOT12_VIDEOS_PER_PRODUCT", 3)


def dispatch_batch_size() -> int:
    """Max videos posted per 30-min cron tick across all accounts."""
    return get_int("BOT12_DISPATCH_BATCH_SIZE", 4)


def per_account_daily_cap() -> int:
    """Hard cap posts/account/day — 30% of each platform's documented max."""
    return get_int("BOT12_PER_ACCOUNT_DAILY_CAP", 3)


def loser_kill_days() -> int:
    return get_int("BOT12_LOSER_KILL_DAYS", 7)


def trust_flag_days() -> int:
    return get_int("BOT12_TRUST_FLAG_DAYS", 30)


# Blocked category regexes (hard wall before Groq score).
BLOCKED_CATEGORY_PATTERNS = (
    r"\b(gun|firearm|ammo|knife|blade)\b",
    r"\b(cbd|thc|kratom|cure[sd]?|miracle|heal[a-z]*)\b",
    r"\b(weight[- ]?loss|diet pill|fat burner)\b",
    r"\b(crypto|nft|forex|trading signals)\b",
)


__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "posting_live",
    "dry_run",
    "has_tts_api",
    "has_firecrawl",
    "markets",
    "daily_product_limit",
    "min_score_threshold",
    "min_commission_absolute",
    "videos_per_product",
    "dispatch_batch_size",
    "per_account_daily_cap",
    "loser_kill_days",
    "trust_flag_days",
    "BLOCKED_CATEGORY_PATTERNS",
]
