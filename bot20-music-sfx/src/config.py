"""Bot 20 settings. Fires require_bot_id({"bot20"}) on import."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot20"})


# ─── Kill-switches ───────────────────────────────────────────────────────
def upload_live() -> bool:
    return get_bool("BOT20_UPLOAD_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT20_DRY_RUN", default=True)


# ─── Credential presence ─────────────────────────────────────────────────
def has_suno() -> bool:
    return not is_placeholder(get("BOT20_SUNO_API_KEY"))


def has_stable_audio() -> bool:
    return not is_placeholder(get("BOT20_STABLE_AUDIO_API_KEY"))


def has_audiojungle() -> bool:
    return not is_placeholder(get("BOT20_AUDIOJUNGLE_SESSION"))


def has_pond5() -> bool:
    return not (
        is_placeholder(get("BOT20_POND5_FTP_USER"))
        or is_placeholder(get("BOT20_POND5_FTP_PASS"))
    )


def has_bandcamp() -> bool:
    return not is_placeholder(get("BOT20_BANDCAMP_SESSION"))


def has_gumroad() -> bool:
    return not is_placeholder(get("BOT20_GUMROAD_TOKEN"))


# ─── Tunables ────────────────────────────────────────────────────────────
def daily_track_limit() -> int:
    return get_int("BOT20_DAILY_TRACK_LIMIT", 50)


def suno_per_day() -> int:
    return get_int("BOT20_SUNO_PER_DAY", 20)


def stable_audio_per_day() -> int:
    return get_int("BOT20_STABLE_AUDIO_PER_DAY", 30)


def min_total_score() -> int:
    return get_int("BOT20_MIN_TOTAL_SCORE", 70)


__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "upload_live",
    "dry_run",
    "has_suno",
    "has_stable_audio",
    "has_audiojungle",
    "has_pond5",
    "has_bandcamp",
    "has_gumroad",
    "daily_track_limit",
    "suno_per_day",
    "stable_audio_per_day",
    "min_total_score",
]
