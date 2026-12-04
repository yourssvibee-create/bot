"""Bot 17 settings. Fires require_bot_id({"bot17"}) on import."""
from __future__ import annotations

import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot17"})


# ─── Kill-switches ───────────────────────────────────────────────────────
def listing_live() -> bool:
    return get_bool("BOT17_LISTING_LIVE", default=False)


def payout_live() -> bool:
    return get_bool("BOT17_PAYOUT_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT17_DRY_RUN", default=True)


# ─── Credential presence ─────────────────────────────────────────────────
def has_stripe() -> bool:
    return not (
        is_placeholder(get("BOT17_STRIPE_PRICE_IDS_JSON"))
        or is_placeholder(get("BOT17_STRIPE_WEBHOOK_SECRET"))
    )


def has_apollo() -> bool:
    return not is_placeholder(get("BOT17_APOLLO_API_KEY"))


def has_youtube() -> bool:
    return not is_placeholder(get("BOT17_YOUTUBE_API_KEY"))


def has_firecrawl() -> bool:
    return not is_placeholder(get("BOT17_FIRECRAWL_API_KEY"))


def has_upwork() -> bool:
    return not is_placeholder(get("BOT17_UPWORK_SESSION_COOKIES"))


def has_wise() -> bool:
    return not is_placeholder(get("BOT17_WISE_API_KEY"))


def has_payoneer() -> bool:
    return not is_placeholder(get("BOT17_PAYONEER_API_KEY"))


def has_gdrive() -> bool:
    return not (
        is_placeholder(get("BOT17_GDRIVE_SERVICE_ACCOUNT_JSON"))
        or is_placeholder(get("BOT17_GDRIVE_PARENT_FOLDER_ID"))
    )


# ─── Tunables ────────────────────────────────────────────────────────────
def daily_dm_cap() -> int:
    return get_int("BOT17_DAILY_DM_CAP", 50)


def per_account_dm_cap() -> int:
    return get_int("BOT17_PER_ACCOUNT_DM_CAP", 15)


def qa_auto_pass_threshold() -> int:
    return get_int("BOT17_QA_AUTO_PASS_THRESHOLD", 90)


def qa_human_review_threshold() -> int:
    return get_int("BOT17_QA_HUMAN_REVIEW_THRESHOLD", 70)


def payout_hold_days() -> int:
    return get_int("BOT17_PAYOUT_HOLD_DAYS", 7)


def revision_fee_usd() -> int:
    return get_int("BOT17_REVISION_FEE_USD", 50)


def monthly_budget_usd() -> int:
    return get_int("BOT17_MONTHLY_BUDGET_USD", 100)


def subdomain() -> str:
    return get("BOT17_SUBDOMAIN", default="videoagency.ominvo.com") or ""


def agency_name() -> str:
    v = get("BOT17_AGENCY_NAME")
    return "" if is_placeholder(v) else (v or "")


def stripe_price_ids() -> dict[str, str]:
    """Parse BOT17_STRIPE_PRICE_IDS_JSON into a dict.

    Expected shape:
      {"video_starter": "price_X", "video_retainer": "price_Y",
       "ugc_starter":   "price_Z", "ugc_retainer":   "price_W"}
    """
    raw = get("BOT17_STRIPE_PRICE_IDS_JSON")
    if is_placeholder(raw) or not raw:
        return {}
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}


# ─── Guard: block live mode without creds ────────────────────────────────
def assert_listing_ok() -> None:
    if not listing_live():
        raise PermissionError("BOT17_LISTING_LIVE=false — listing is disabled.")
    if not has_stripe():
        raise PermissionError("BOT17_LISTING_LIVE=true but Stripe credentials are placeholder.")


def assert_payout_ok() -> None:
    if not payout_live():
        raise PermissionError("BOT17_PAYOUT_LIVE=false — payouts disabled.")
    if not (has_wise() or has_payoneer()):
        raise PermissionError("BOT17_PAYOUT_LIVE=true but no Wise/Payoneer credentials present.")


__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "listing_live",
    "payout_live",
    "dry_run",
    "has_stripe",
    "has_apollo",
    "has_youtube",
    "has_firecrawl",
    "has_upwork",
    "has_wise",
    "has_payoneer",
    "has_gdrive",
    "daily_dm_cap",
    "per_account_dm_cap",
    "qa_auto_pass_threshold",
    "qa_human_review_threshold",
    "payout_hold_days",
    "revision_fee_usd",
    "monthly_budget_usd",
    "subdomain",
    "agency_name",
    "stripe_price_ids",
    "assert_listing_ok",
    "assert_payout_ok",
]
