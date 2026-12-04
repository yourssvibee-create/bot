"""Bot 19 settings. Fires require_bot_id({"bot15"}) on import."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot15"})


# ─── Kill-switches ───────────────────────────────────────────────────────
def pitch_live() -> bool:
    return get_bool("BOT15_PITCH_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT15_DRY_RUN", default=True)


# ─── Credential presence checks ──────────────────────────────────────────
def has_twitch_api() -> bool:
    return not (
        is_placeholder(get("BOT15_TWITCH_CLIENT_ID"))
        or is_placeholder(get("BOT15_TWITCH_CLIENT_SECRET"))
    )


def has_resend() -> bool:
    return not is_placeholder(get("BOT15_RESEND_API_KEY"))


def has_stripe() -> bool:
    return not is_placeholder(get("BOT15_STRIPE_SECRET"))


def markets() -> list[str]:
    raw = get("BOT15_MARKETS", default="US,CA,GB,AU,NZ") or "US"
    return [m.strip().upper() for m in raw.split(",") if m.strip()]


# ─── Tunables ────────────────────────────────────────────────────────────
def min_followers() -> int:
    return get_int("BOT15_MIN_FOLLOWERS", 10_000)


def daily_pitch_limit() -> int:
    return get_int("BOT15_DAILY_PITCH_LIMIT", 50)


def dashboard_url() -> str:
    return get("BOT15_DASHBOARD_URL", default="https://streamanalytics.ominvo.com") or ""


def stripe_price_id() -> str:
    return get("BOT15_STRIPE_PRICE_ID", default="") or ""


def pitch_from() -> str:
    return get("BOT15_PITCH_FROM", default="analytics@ominvo.com") or ""


__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "pitch_live",
    "dry_run",
    "has_twitch_api",
    "has_resend",
    "has_stripe",
    "markets",
    "min_followers",
    "daily_pitch_limit",
    "dashboard_url",
    "stripe_price_id",
    "pitch_from",
]
