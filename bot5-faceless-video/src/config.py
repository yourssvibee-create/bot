"""Bot 5 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot5 must import from here, not from shared.config
directly, so the require_bot_id({"bot5"}) guard is enforced on import.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot5"})


# ─── Kill-switches (must BOTH be in the right state to publish) ─────────
#
# Reading BOT5_POSTING_LIVE at call-sites (not at import-time) so a test
# or a one-shot script can set it in os.environ before calling.
def upload_live() -> bool:
    """Alias for posting_live_enabled() — matches the Bot 5 voice-pack
    brief's `BOT5_UPLOAD_LIVE` naming. The underlying env var is still
    `BOT5_POSTING_LIVE`; this function just renames the readable call site
    for the new niche modules.
    """
    return posting_live_enabled()


def posting_live_enabled() -> bool:
    """Gate for any upload that would make a video publicly visible.

    Returns True only if BOT5_POSTING_LIVE env is truthy. Any caller that
    bypasses this helper and reads the env directly is a code smell.
    """
    return get_bool("BOT5_POSTING_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT5_DRY_RUN", default=True)


# ─── Credential presence checks (use is_placeholder so TODO_* reads false) ─
def has_yt_oauth(channel_slug: str) -> bool:
    return not (
        is_placeholder(get(f"BOT5_YT_{channel_slug.upper()}_CLIENT_ID"))
        or is_placeholder(get(f"BOT5_YT_{channel_slug.upper()}_CLIENT_SECRET"))
        or is_placeholder(get(f"BOT5_YT_{channel_slug.upper()}_REFRESH_TOKEN"))
    )


def has_session_enc_key() -> bool:
    return not is_placeholder(get("BOT5_SESSION_ENC_KEY"))


# ─── Niches (3 YT channels, one per niche) ──────────────────────────────
def niches() -> list[str]:
    raw = get("BOT5_NICHES", "")
    return [n.strip() for n in (raw or "").split(",") if n.strip()]


# ─── Tunables ───────────────────────────────────────────────────────────
def shorts_per_niche_per_day() -> int:
    return get_int("BOT5_SHORTS_PER_NICHE_PER_DAY", 3)


def longform_per_niche_per_week() -> int:
    return get_int("BOT5_LONGFORM_PER_NICHE_PER_WEEK", 2)


def virality_min_score() -> int:
    return get_int("BOT5_VIRALITY_MIN_SCORE", 70)


__all__ = [
    "posting_live_enabled",
    "upload_live",
    "dry_run",
    "has_yt_oauth",
    "has_session_enc_key",
    "niches",
    "shorts_per_niche_per_day",
    "longform_per_niche_per_week",
    "virality_min_score",
]
