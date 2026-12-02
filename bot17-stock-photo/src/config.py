"""Bot 17 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot17 must import from here, not from shared.config
directly, so the require_bot_id({"bot17"}) guard is enforced on import.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot17"})


# ─── Kill-switches ───────────────────────────────────────────────────────
def upload_live() -> bool:
    """Master gate. No external marketplace upload fires unless this is true
    AND a Telegram batch-approval tap has been recorded for the image's concept.
    """
    return get_bool("BOT17_UPLOAD_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT17_DRY_RUN", default=True)


# ─── Credential presence checks ──────────────────────────────────────────
def has_adobe() -> bool:
    return not (
        is_placeholder(get("BOT17_ADOBE_STOCK_API_KEY"))
        or is_placeholder(get("BOT17_ADOBE_STOCK_CONTRIBUTOR_ID"))
    )


def has_shutterstock() -> bool:
    return not (
        is_placeholder(get("BOT17_SHUTTERSTOCK_API_KEY"))
        or is_placeholder(get("BOT17_SHUTTERSTOCK_CONTRIBUTOR_ID"))
    )


def has_freepik() -> bool:
    return not is_placeholder(get("BOT17_FREEPIK_API_KEY"))


def has_pond5() -> bool:
    return not (
        is_placeholder(get("BOT17_POND5_FTP_USER"))
        or is_placeholder(get("BOT17_POND5_FTP_PASS"))
    )


def has_pinterest() -> bool:
    return not is_placeholder(get("BOT17_PINTEREST_COOKIES_JSON"))


def has_behance() -> bool:
    return not is_placeholder(get("BOT17_BEHANCE_COOKIES_JSON"))


def has_instagram() -> bool:
    return not is_placeholder(get("BOT17_IG_COOKIES_JSON"))


def has_huggingface() -> bool:
    return not is_placeholder(get("HUGGINGFACE_API_KEY"))


# ─── Tunables ────────────────────────────────────────────────────────────
def daily_image_target() -> int:
    return get_int("BOT17_DAILY_IMAGE_TARGET", 100)


def concepts_per_run() -> int:
    return get_int("BOT17_CONCEPTS_PER_RUN", 8)


def angles_per_concept() -> int:
    return get_int("BOT17_ANGLES_PER_CONCEPT", 4)


def palettes_per_angle() -> int:
    return get_int("BOT17_PALETTES_PER_ANGLE", 3)


def dedup_window_days() -> int:
    return get_int("BOT17_DEDUP_WINDOW_DAYS", 90)


def flux_model() -> str:
    return get("BOT17_FLUX_MODEL", "black-forest-labs/FLUX.1-dev")


def upscale_threshold_px() -> int:
    return get_int("BOT17_UPSCALE_THRESHOLD_PX", 3840)


# Per-platform daily upload caps (authoritative — rate_limiter reads these).
def platform_caps() -> dict[str, int]:
    return {
        "adobe":         get_int("BOT17_CAP_ADOBE",        100),
        "shutterstock":  get_int("BOT17_CAP_SHUTTERSTOCK", 100),
        "freepik":       get_int("BOT17_CAP_FREEPIK",      200),
        "pond5":         get_int("BOT17_CAP_POND5",         50),
    }


# Weighting for concept scorer (all 0–100 subscores combine into total_score).
SCORE_WEIGHTS = {
    "demand":    0.35,
    "saturation": -0.20,   # negative — lower saturation is better
    "safety":    0.20,
    "lucrative": 0.15,
    "flux_fit":  0.10,
}

CATEGORIES = ("business", "lifestyle", "isolated", "abstract", "concept")
ANGLES = ("hero", "wide", "flatlay", "conceptual")

__all__ = [
    "get", "get_bool", "get_int", "is_placeholder",
    "upload_live", "dry_run",
    "has_adobe", "has_shutterstock", "has_freepik", "has_pond5",
    "has_pinterest", "has_behance", "has_instagram", "has_huggingface",
    "daily_image_target", "concepts_per_run", "angles_per_concept",
    "palettes_per_angle", "dedup_window_days",
    "flux_model", "upscale_threshold_px", "platform_caps",
    "SCORE_WEIGHTS", "CATEGORIES", "ANGLES",
]
