"""Bot 9 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot9 must import from here, not from shared.config
directly, so the require_bot_id({"bot9"}) guard is enforced on import.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot9"})


# ─── Kill-switches ───────────────────────────────────────────────────────
def publish_live() -> bool:
    """Master gate. No external publish call fires unless this is true
    AND a Telegram approval tap has been recorded for the edition.
    """
    return get_bool("BOT9_PUBLISH_LIVE", default=False)


def dry_run() -> bool:
    return get_bool("BOT9_DRY_RUN", default=True)


# ─── Credential presence checks ──────────────────────────────────────────
def has_beehiiv() -> bool:
    return not (
        is_placeholder(get("BOT9_BEEHIIV_API_KEY"))
        or is_placeholder(get("BOT9_BEEHIIV_PUB_ID"))
    )


def has_medium() -> bool:
    return not is_placeholder(get("BOT9_MEDIUM_TOKEN"))


def has_wordpress() -> bool:
    return not is_placeholder(get("BOT9_WORDPRESS_OAUTH"))


def has_blogger() -> bool:
    return not is_placeholder(get("BOT9_BLOGGER_OAUTH"))


def has_devto() -> bool:
    return not is_placeholder(get("BOT9_DEVTO_API_KEY"))


def has_hashnode() -> bool:
    return not is_placeholder(get("BOT9_HASHNODE_API_KEY"))


def has_notion() -> bool:
    return not (
        is_placeholder(get("BOT9_NOTION_TOKEN"))
        or is_placeholder(get("BOT9_NOTION_DB_ID"))
    )


def has_tumblr() -> bool:
    return not is_placeholder(get("BOT9_TUMBLR_OAUTH"))


def has_mirror() -> bool:
    return not is_placeholder(get("BOT9_MIRROR_API_KEY"))


def has_linkedin_session() -> bool:
    return not is_placeholder(get("BOT9_LINKEDIN_SESSION_COOKIES"))


def has_substack_session() -> bool:
    return not is_placeholder(get("BOT9_SUBSTACK_SESSION_COOKIES"))


# ─── Tunables ────────────────────────────────────────────────────────────
def canonical_base() -> str:
    """Canonical host used on EVERY republish. Hard-enforced in publisher.py.
    Locked to blog.ominvo.com per voice pack v2 — the blog is the SEO master,
    Beehiiv + 10 republishes all canonical back to it.
    """
    return get("BOT9_CANONICAL_BASE", "https://blog.ominvo.com").rstrip("/")


def platform_stagger_minutes() -> int:
    """Minutes between successive platform dispatches (organic-looking spread)."""
    return get_int("BOT9_PLATFORM_STAGGER_MIN", 12)


def dedup_window_days() -> int:
    """SimHash topic dedup window."""
    return get_int("BOT9_TOPIC_DEDUP_DAYS", 60)


__all__ = [
    "get",
    "get_bool",
    "get_int",
    "is_placeholder",
    "publish_live",
    "dry_run",
    "has_beehiiv",
    "has_medium",
    "has_wordpress",
    "has_blogger",
    "has_devto",
    "has_hashnode",
    "has_notion",
    "has_tumblr",
    "has_mirror",
    "has_linkedin_session",
    "has_substack_session",
    "canonical_base",
    "platform_stagger_minutes",
    "dedup_window_days",
]
