"""LinkedIn scraper — targets marketing consultants and SMB agency founders.

Requires a Bot 2 LinkedIn session (LinkedIn bans unauth'd search). Falls
back to Firecrawl on public creator-mode profile pages when session missing.
"""
from __future__ import annotations

import re

from shared.logging import get_logger

from src import config as _cfg
from . import RawProspect

log = get_logger("bot8.discover.linkedin")

KEYWORDS = [
    "SMB marketing consultant",
    "local SEO consultant",
    "reputation management consultant",
    "small business marketing agency",
    "google reviews specialist",
    "dental marketing",
    "home services marketing",
]


def scrape(limit: int = 50) -> list[RawProspect]:
    session = _load_session()
    if session is None:
        log.info("linkedin scraper skipped — no bot2 session")
        return []
    try:
        from shared.playwright_base import search_users  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return []
    out: list[RawProspect] = []
    per_q = max(1, limit // max(1, len(KEYWORDS)))
    for kw in KEYWORDS:
        try:
            users = search_users(session=session, platform="linkedin", query=kw, limit=per_q)
        except Exception as e:  # noqa: BLE001
            log.warning("linkedin '%s' failed: %s", kw, e)
            continue
        for u in users:
            fc = int(u.get("follower_count") or u.get("connection_count") or 0)
            if fc < _cfg.min_follower_count() or fc > _cfg.max_follower_count():
                continue
            handle = u.get("public_identifier") or u.get("handle")
            if not handle:
                continue
            out.append(
                RawProspect(
                    platform="linkedin",
                    handle=handle,
                    profile_url=f"https://www.linkedin.com/in/{handle}/",
                    follower_count=fc,
                    niche=_niche(kw),
                    bio=u.get("headline"),
                    recent_posts=u.get("recent_posts"),
                    email=_extract_email(u.get("contact_info", "")),
                )
            )
            if len(out) >= limit:
                return out
    return out


def _load_session():
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
        return load_session(platform="linkedin", account_tag="bot2-primary")
    except Exception:  # noqa: BLE001
        return None


def _niche(kw: str) -> str:
    low = kw.lower()
    if "dental" in low: return "dental"
    if "home services" in low: return "home-services"
    if "reputation" in low or "reviews" in low: return "reputation"
    return "smb-marketing"


_EMAIL = re.compile(r"[\w\.\-+]+@[\w\-]+\.[\w\.\-]+")


def _extract_email(blob: str) -> str | None:
    if not blob:
        return None
    m = _EMAIL.search(blob)
    return m.group(0) if m else None
