"""Instagram scraper — hashtag-based, uses instagrapi via a Bot 2 session
when available. Public endpoints are rate-limited aggressively so this
module caps itself at HASHTAGS × 10 users per nightly pass.
"""
from __future__ import annotations

from shared.logging import get_logger

from src import config as _cfg
from . import RawProspect

log = get_logger("bot8.discover.instagram")

HASHTAGS = [
    "smallbusinessmarketing", "localbusinesstips", "googlereviews",
    "dentalmarketing", "restaurantmarketing", "smbgrowth",
]


def scrape(limit: int = 50) -> list[RawProspect]:
    try:
        from instagrapi import Client  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        log.info("instagram scraper: instagrapi not installed")
        return []

    settings = _load_bot2_ig_settings()
    if settings is None:
        log.info("instagram scraper: no bot2 IG session — skipping")
        return []
    cl = Client()
    try:
        cl.set_settings(settings)
    except Exception as e:  # noqa: BLE001
        log.warning("set_settings failed: %s", e)
        return []
    out: list[RawProspect] = []
    per_tag = max(1, limit // max(1, len(HASHTAGS)))
    for tag in HASHTAGS:
        try:
            medias = cl.hashtag_medias_recent(tag, amount=per_tag)
        except Exception as e:  # noqa: BLE001
            log.warning("ig hashtag '%s' failed: %s", tag, e)
            continue
        seen: set[str] = set()
        for m in medias:
            u = getattr(m, "user", None)
            if u is None:
                continue
            handle = getattr(u, "username", None)
            if not handle or handle in seen:
                continue
            seen.add(handle)
            try:
                info = cl.user_info_by_username(handle)
                fc = int(getattr(info, "follower_count", 0) or 0)
            except Exception:  # noqa: BLE001
                continue
            if fc < _cfg.min_follower_count() or fc > _cfg.max_follower_count():
                continue
            out.append(
                RawProspect(
                    platform="instagram",
                    handle=handle,
                    profile_url=f"https://www.instagram.com/{handle}/",
                    follower_count=fc,
                    niche=_niche(tag),
                    bio=getattr(info, "biography", None),
                )
            )
            if len(out) >= limit:
                return out
    return out


def _load_bot2_ig_settings():
    try:
        from shared.session_store import load_session_blob  # type: ignore[import-not-found]
        return load_session_blob(platform="instagram", account_tag="bot2-primary")
    except Exception:  # noqa: BLE001
        return None


def _niche(tag: str) -> str:
    low = tag.lower()
    if "dental" in low: return "dental"
    if "restaurant" in low: return "restaurant"
    if "review" in low: return "reputation"
    return "smb-marketing"
