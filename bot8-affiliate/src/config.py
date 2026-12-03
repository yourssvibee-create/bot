"""Bot 8 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot8 must import from here, not from shared.config
directly, so the require_bot_id({"bot8"}) guard is enforced on import.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot8"})


# ─── Kill-switches (both must flip + per-row Telegram tap to act) ─────────
def outreach_live() -> bool:
    """Gate on every outbound DM. False by default.

    Dispatcher raises PermissionError unless this is true AND the row has
    an approved_at timestamp from the Telegram callback.
    """
    return get_bool("BOT8_OUTREACH_LIVE", default=False)


def payout_live() -> bool:
    """Gate on every Stripe Connect transfer. False by default."""
    return get_bool("BOT8_PAYOUT_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT8_DRY_RUN", default=True)


# ─── Credential presence checks ──────────────────────────────────────────
def has_stripe_connect() -> bool:
    return not (
        is_placeholder(get("BOT8_STRIPE_CONNECT_SECRET_KEY"))
        or is_placeholder(get("BOT8_STRIPE_WEBHOOK_SECRET"))
    )


def has_ominvo_api() -> bool:
    return not (
        is_placeholder(get("BOT8_OMINVO_API_BASE_URL"))
        or is_placeholder(get("BOT8_OMINVO_API_KEY"))
    )


def has_reddit_creds() -> bool:
    return not (
        is_placeholder(get("BOT8_REDDIT_SCRIPT_CLIENT_ID"))
        or is_placeholder(get("BOT8_REDDIT_SCRIPT_SECRET"))
    )


def has_firecrawl() -> bool:
    return not is_placeholder(get("FIRECRAWL_API_KEY"))


# ─── Tunables ────────────────────────────────────────────────────────────
def prospects_per_run() -> int:
    """How many fresh prospects to queue each nightly pass (top-N by score)."""
    return get_int("BOT8_PROSPECTS_PER_RUN", 50)


def min_score_threshold() -> int:
    """Groq scoring threshold, 0-100. Below this → auto-reject."""
    return get_int("BOT8_MIN_SCORE_THRESHOLD", 70)


def daily_dm_cap_per_account() -> int:
    """Max DMs each Bot 2 session sends across all platforms in 24h.

    Deliberately under documented platform caps to protect accounts that
    already carry Bot 1/2 content load.
    """
    return get_int("BOT8_DAILY_DM_CAP", 15)


def outreach_batch_size() -> int:
    """Per 2h cron tick: at most this many DMs dispatched."""
    return get_int("BOT8_OUTREACH_BATCH_SIZE", 10)


def touch_cadence_days() -> tuple[int, int, int]:
    """Day offsets for the 3-touch sequence from first contact."""
    return (0, 3, 7)


def commission_rate() -> float:
    """20% of recurring MRR, paid month-after."""
    return 0.20


def min_follower_count() -> int:
    return get_int("BOT8_MIN_FOLLOWERS", 1_000)


def max_follower_count() -> int:
    return get_int("BOT8_MAX_FOLLOWERS", 50_000)


def dormant_days_threshold() -> int:
    """Affiliate with 0 referrals and no logins this many days → nudge."""
    return get_int("BOT8_DORMANT_DAYS", 30)


def webhook_base_url() -> str:
    """Public URL where Ominvo signup + Stripe webhooks POST to."""
    return get("BOT8_WEBHOOK_BASE_URL", default="https://bot8-webhook.ominvo.com") or ""


def affiliate_dashboard_url() -> str:
    return get("BOT8_AFFILIATE_DASHBOARD_URL", default="https://affiliates.ominvo.com") or ""


__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "outreach_live",
    "payout_live",
    "dry_run",
    "has_stripe_connect",
    "has_ominvo_api",
    "has_reddit_creds",
    "has_firecrawl",
    "prospects_per_run",
    "min_score_threshold",
    "daily_dm_cap_per_account",
    "outreach_batch_size",
    "touch_cadence_days",
    "commission_rate",
    "min_follower_count",
    "max_follower_count",
    "dormant_days_threshold",
    "webhook_base_url",
    "affiliate_dashboard_url",
]
