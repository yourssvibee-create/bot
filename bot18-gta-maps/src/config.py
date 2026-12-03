"""Bot 18 settings. Fires require_bot_id({"bot18"}) on import."""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot18"})


# ─── Kill-switches ───────────────────────────────────────────────────────
def upload_live() -> bool:
    """Gate on Rockstar Social Club upload. False by default."""
    return get_bool("BOT18_UPLOAD_LIVE", default=False)


def pitch_live() -> bool:
    return get_bool("BOT18_PITCH_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT18_DRY_RUN", default=True)


# ─── Credential presence ─────────────────────────────────────────────────
def has_rsc_session() -> bool:
    return not is_placeholder(get("BOT18_RSC_SESSION"))


def has_flux() -> bool:
    return not is_placeholder(get("BOT18_FLUX_API_KEY"))


def has_youtube_api() -> bool:
    return not is_placeholder(get("BOT18_YT_API_KEY"))


def has_twitch_api() -> bool:
    return not (
        is_placeholder(get("BOT18_TWITCH_CLIENT_ID"))
        or is_placeholder(get("BOT18_TWITCH_CLIENT_SECRET"))
    )


def has_resend() -> bool:
    return not is_placeholder(get("BOT18_RESEND_API_KEY"))


def has_gumroad() -> bool:
    return not is_placeholder(get("BOT18_GUMROAD_TOKEN"))


# ─── Tunables ────────────────────────────────────────────────────────────
def maps_per_night() -> int:
    return get_int("BOT18_MAPS_PER_NIGHT", 7)


def pitch_every_days() -> int:
    return get_int("BOT18_PITCH_EVERY_DAYS", 4)


def creator_pitch_cap() -> int:
    return get_int("BOT18_CREATOR_PITCH_CAP", 200)


def drivable_mask_path() -> Path:
    return Path(get("BOT18_DRIVABLE_MASK_PATH") or "data/gta_drivable_mask.npy")


def pitch_from() -> str:
    return get("BOT18_PITCH_FROM", default="maps@ominvo.com") or ""


__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "upload_live",
    "pitch_live",
    "dry_run",
    "has_rsc_session",
    "has_flux",
    "has_youtube_api",
    "has_twitch_api",
    "has_resend",
    "has_gumroad",
    "maps_per_night",
    "pitch_every_days",
    "creator_pitch_cap",
    "drivable_mask_path",
    "pitch_from",
]
