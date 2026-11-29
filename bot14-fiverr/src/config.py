"""Bot 14 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot14 must import from here, not from shared.config
directly, so the require_bot_id({"bot14"}) guard is enforced on import.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot14"})


# ─── Kill-switches (must BOTH be true to publish) ────────────────────────
#
# Reading BOT14_LISTING_PUBLISH at call-sites (not at import-time) so a
# test or a one-shot script can set it in os.environ before calling.
def listing_publish_enabled() -> bool:
    """Gate for any write that would make a Fiverr gig visible publicly.

    Returns True only if BOT14_LISTING_PUBLISH env is truthy. Any caller
    that bypasses this helper and reads the env directly is a code smell.
    """
    return get_bool("BOT14_LISTING_PUBLISH", default=False)


def dry_run() -> bool:
    return get_bool("BOT14_DRY_RUN", default=True)


# ─── Credential presence checks (use is_placeholder so TODO_* reads false) ─
def has_fiverr_api() -> bool:
    return not is_placeholder(get("BOT14_FIVERR_SELLER_API_KEY"))


def has_meta_token() -> bool:
    return not is_placeholder(get("BOT14_META_APP_TOKEN"))


def has_reddit_creds() -> bool:
    return not (
        is_placeholder(get("BOT14_REDDIT_SCRIPT_CLIENT_ID"))
        or is_placeholder(get("BOT14_REDDIT_SCRIPT_SECRET"))
    )


def has_session_enc_key() -> bool:
    return not is_placeholder(get("BOT14_SESSION_ENC_KEY"))


# ─── Tunables ────────────────────────────────────────────────────────────
def candidates_per_run() -> int:
    return get_int("BOT14_RESEARCH_CANDIDATES_PER_RUN", 20)


def research_cache_ttl_hours() -> int:
    return get_int("BOT14_RESEARCH_CACHE_TTL_HOURS", 24)


def proxy_failure_threshold() -> int:
    return get_int("BOT14_PROXY_FAILURE_THRESHOLD", 3)


# Re-export what callers typically want.
__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "listing_publish_enabled",
    "dry_run",
    "has_fiverr_api",
    "has_meta_token",
    "has_reddit_creds",
    "has_session_enc_key",
    "candidates_per_run",
    "research_cache_ttl_hours",
    "proxy_failure_threshold",
]
