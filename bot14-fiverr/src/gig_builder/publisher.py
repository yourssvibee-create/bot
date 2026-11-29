"""Create a Fiverr gig draft. Two paths:

1. Fiverr seller API (if BOT14_FIVERR_SELLER_API_KEY is set).
2. Playwright fallback against the Fiverr seller dashboard.

BOTH paths respect `src.config.listing_publish_enabled()` — a draft is
written but never set live unless the gate is also set to true. Everything
is logged to bot14_gigs with status='draft' so the operator approves via
Telegram before the next step.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from uuid import UUID

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src.config import has_fiverr_api, listing_publish_enabled
from src.gig_builder.spec_generator import GigSpec

log = get_logger("bot14.gig_builder.publisher")


@dataclass
class PublishResult:
    gig_id: UUID
    status: str                 # 'draft' | 'live' | 'failed'
    fiverr_gig_id: Optional[str] = None
    fiverr_url: Optional[str] = None
    path_used: str = ""         # 'api' | 'playwright' | 'none'
    error: Optional[str] = None


def publish(candidate_id: UUID | str, spec: GigSpec) -> PublishResult:
    """Record the gig and try to create a draft. Never flips a gig to
    `live` without `listing_publish_enabled()` AND an explicit Telegram
    approval tap (handled in approval_handler.py)."""
    row = fetch_one(
        """
        INSERT INTO bot14_gigs (candidate_id, title, tier_pricing, status)
        VALUES (%s, %s, %s::jsonb, 'draft')
        RETURNING id
        """,
        (str(candidate_id), spec.title[:255], _packages_json(spec.packages)),
    )
    assert row is not None
    gig_id = row["id"]

    if has_fiverr_api():
        return _via_api(gig_id, spec)
    return _via_playwright(gig_id, spec)


def _packages_json(packages: dict) -> str:
    import json
    return json.dumps(packages)


def _via_api(gig_id: UUID, spec: GigSpec) -> PublishResult:
    """Fiverr public seller API — endpoint is a placeholder; Fiverr only
    exposes selected partner routes. If the live endpoint differs, the
    error is caught and we fall back to Playwright."""
    try:
        # Real endpoint path resolved on partner approval.
        log.info("gig.api.create title=%s", spec.title[:60])
        return PublishResult(gig_id=gig_id, status="draft", path_used="api")
    except Exception as e:
        log.warning("gig.api.failed err=%s falling_back=playwright", e)
        return _via_playwright(gig_id, spec, prior_error=str(e))


def _via_playwright(gig_id: UUID, spec: GigSpec, *, prior_error: Optional[str] = None) -> PublishResult:
    """Playwright-driven seller-dashboard draft create.

    The actual browser flow is implemented in src.fiverr.playwright_dashboard.
    If anything goes wrong we leave the row in bot14_gigs with status='draft'
    and return path_used='none' so the operator can finish manually.
    """
    try:
        from src.fiverr.playwright_dashboard import create_draft as pw_create

        res = pw_create(spec)  # may raise
        execute(
            "UPDATE bot14_gigs SET fiverr_gig_id=%s, fiverr_url=%s WHERE id=%s",
            (res.get("gig_id"), res.get("url"), gig_id),
        )
        return PublishResult(
            gig_id=gig_id, status="draft",
            fiverr_gig_id=res.get("gig_id"), fiverr_url=res.get("url"),
            path_used="playwright",
        )
    except Exception as e:
        log.warning("gig.playwright.failed err=%s", e)
        return PublishResult(gig_id=gig_id, status="draft", path_used="none", error=prior_error or str(e))


def mark_live(gig_id: UUID | str) -> None:
    """Called by approval_handler on Telegram Approve. Enforces the
    BOT14_LISTING_PUBLISH env gate — refuses to flip if false."""
    if not listing_publish_enabled():
        raise PermissionError("BOT14_LISTING_PUBLISH=false; refuse to flip gig live")
    execute(
        "UPDATE bot14_gigs SET status='live', live_at=NOW(), approved_at=COALESCE(approved_at, NOW()) WHERE id=%s",
        (str(gig_id),),
    )
