"""X/Twitter scraper — finds micro-influencers posting about SMB marketing,
reputation management, local biz, reviews.

Uses Bot 2 session_store (logged-in cookies) for auth'd searches. Falls
back to Firecrawl for public search pages when sessions are unavailable.
"""
from __future__ import annotations

import re
from typing import Iterable

from shared.logging import get_logger

from src import config as _cfg
from . import RawProspect

log = get_logger("bot8.discover.x")


SEARCH_QUERIES = [
    "small business marketing min_followers:1000 -filter:verified",
    "local SEO -filter:verified",
    "google reviews -filter:verified",
    "reputation management -filter:verified",
    "restaurant marketing -filter:verified",
    "dental marketing -filter:verified",
    "chiropractor marketing -filter:verified",
    "law firm marketing -filter:verified",
    "SMB growth -filter:verified",
]


def scrape(limit: int = 50) -> list[RawProspect]:
    """Returns up to `limit` RawProspect from X search.

    Credential-gated: no Bot 2 X session + no Firecrawl → returns []
    without raising, so the nightly keeps running on other surfaces.
    """
    out: list[RawProspect] = []
    try:
        session = _load_bot2_x_session()
    except Exception as e:  # noqa: BLE001
        log.warning("bot2 x session unavailable: %s — falling back", e)
        session = None

    if session:
        out.extend(_scrape_via_session(session, limit=limit))
    elif _cfg.has_firecrawl():
        out.extend(_scrape_via_firecrawl(limit=limit))
    else:
        log.info("x scraper: no session and no firecrawl — skipping")
    return out


def _load_bot2_x_session():
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return None
    try:
        return load_session(platform="x", account_tag="bot2-primary")
    except Exception:  # noqa: BLE001
        return None


def _scrape_via_session(session, *, limit: int) -> list[RawProspect]:
    """Playwright-driven authenticated search. Deliberately a slim stub
    that depends on shared.playwright_base — real implementation hangs
    on that class's search() helper, kept tight to avoid duplicating
    Bot 2's scraping engine here.
    """
    try:
        from shared.playwright_base import search_users  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        log.info("playwright_base.search_users not available — session path disabled")
        return []
    collected: list[RawProspect] = []
    per_query = max(1, limit // max(1, len(SEARCH_QUERIES)))
    for q in SEARCH_QUERIES:
        try:
            users: Iterable[dict] = search_users(session=session, platform="x", query=q, limit=per_query)
        except Exception as e:  # noqa: BLE001
            log.warning("x search '%s' failed: %s", q, e)
            continue
        for u in users:
            fc = int(u.get("follower_count") or 0)
            if fc < _cfg.min_follower_count() or fc > _cfg.max_follower_count():
                continue
            collected.append(
                RawProspect(
                    platform="x",
                    handle=str(u["handle"]).lstrip("@"),
                    profile_url=f"https://x.com/{u['handle'].lstrip('@')}",
                    follower_count=fc,
                    engagement_rate=u.get("engagement_rate"),
                    niche=_infer_niche(q),
                    bio=u.get("bio"),
                    recent_posts=u.get("recent_posts"),
                )
            )
            if len(collected) >= limit:
                return collected
    return collected


def _scrape_via_firecrawl(*, limit: int) -> list[RawProspect]:
    """Fallback: scrape X profile pages found via Google/Firecrawl search
    for our queries. Much less precise than the auth'd path."""
    try:
        from shared.research.firecrawl_client import search as fc_search  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return []
    out: list[RawProspect] = []
    for q in SEARCH_QUERIES:
        try:
            hits = fc_search(q + " site:x.com", limit=10)
        except Exception as e:  # noqa: BLE001
            log.warning("firecrawl search '%s' failed: %s", q, e)
            continue
        for h in hits:
            handle = _handle_from_url(h.get("url", ""))
            if not handle:
                continue
            out.append(
                RawProspect(
                    platform="x",
                    handle=handle,
                    profile_url=h["url"],
                    niche=_infer_niche(q),
                )
            )
            if len(out) >= limit:
                return out
    return out


def _handle_from_url(url: str) -> str | None:
    m = re.match(r"https?://(?:www\.)?x\.com/([A-Za-z0-9_]{2,15})/?$", url)
    return m.group(1) if m else None


def _infer_niche(query: str) -> str:
    q = query.lower()
    if "review" in q or "reputation" in q:
        return "reputation"
    if "local seo" in q:
        return "local-seo"
    if "dental" in q:
        return "dental"
    if "restaurant" in q:
        return "restaurant"
    if "chiropractor" in q:
        return "chiropractor"
    if "law firm" in q:
        return "legal"
    return "smb-marketing"
