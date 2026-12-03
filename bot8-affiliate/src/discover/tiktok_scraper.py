"""TikTok scraper — hashtag + search driven, uses Bot 2 TikTok session."""
from __future__ import annotations

from shared.logging import get_logger

from src import config as _cfg
from . import RawProspect

log = get_logger("bot8.discover.tiktok")

HASHTAGS = [
    "smallbusinesstips", "localbusinessmarketing", "googlereviews",
    "reputationmarketing", "dentalmarketing", "smbgrowth", "homeservicesmarketing",
]


def scrape(limit: int = 50) -> list[RawProspect]:
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
        from shared.playwright_base import tiktok_hashtag_users  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        log.info("tiktok scraper: shared helpers unavailable")
        return []
    try:
        session = load_session(platform="tiktok", account_tag="bot2-primary")
    except Exception:  # noqa: BLE001
        return []
    out: list[RawProspect] = []
    per_tag = max(1, limit // max(1, len(HASHTAGS)))
    for tag in HASHTAGS:
        try:
            users = tiktok_hashtag_users(session=session, hashtag=tag, limit=per_tag)
        except Exception as e:  # noqa: BLE001
            log.warning("tiktok #%s failed: %s", tag, e)
            continue
        for u in users:
            fc = int(u.get("follower_count") or 0)
            if fc < _cfg.min_follower_count() or fc > _cfg.max_follower_count():
                continue
            handle = u.get("unique_id") or u.get("handle")
            if not handle:
                continue
            out.append(
                RawProspect(
                    platform="tiktok",
                    handle=handle,
                    profile_url=f"https://www.tiktok.com/@{handle}",
                    follower_count=fc,
                    engagement_rate=u.get("engagement_rate"),
                    niche=_niche(tag),
                    bio=u.get("signature"),
                )
            )
            if len(out) >= limit:
                return out
    return out


def _niche(tag: str) -> str:
    low = tag.lower()
    if "dental" in low: return "dental"
    if "review" in low or "reputation" in low: return "reputation"
    if "homeservices" in low: return "home-services"
    return "smb-marketing"
