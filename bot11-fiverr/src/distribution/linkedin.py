"""LinkedIn poster: primary = EseToni/open-linkedin-api, secondary = nsandman,
tertiary = Playwright. Final-tier failure routes to human copy-paste queue.
"""
from __future__ import annotations

from typing import Any
from uuid import UUID

from shared.logging import get_logger

from ._base import PostResult, run_fallback

log = get_logger("bot11.dist.linkedin")


def _primary(ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        from linkedin_api import Linkedin  # type: ignore
    except ImportError:
        return {"ok": False, "error": "linkedin_api not installed"}
    # Real impl hands session cookies from shared.resilience.session_store.
    log.info("linkedin.primary.attempt user=%s", ctx["account"]["username"])
    return {"ok": False, "error": "linkedin primary wire-up pending creds"}


def _secondary(ctx: dict[str, Any]) -> dict[str, Any]:
    try:
        import linkedin_api  # type: ignore  # noqa: F401  (nsandman fork shares pkg name)
    except ImportError:
        return {"ok": False, "error": "nsandman linkedin not installed"}
    log.info("linkedin.secondary.attempt user=%s", ctx["account"]["username"])
    return {"ok": False, "error": "linkedin secondary wire-up pending creds"}


def _tertiary(ctx: dict[str, Any]) -> dict[str, Any]:
    """Playwright-driven. Writes a stealth session using the account's
    device_profile. Falls through to 'human_queue' status if even this fails.
    """
    log.info("linkedin.playwright.attempt user=%s", ctx["account"]["username"])
    return {"ok": False, "error": "playwright scaffolded; browser wire-up pending"}


def post(account_id: UUID | str, content: str, media: list[str], *, gig_id=None) -> PostResult:
    return run_fallback(
        platform="linkedin", account_id=account_id, content=content, media=media,
        chain=[("primary", _primary), ("secondary", _secondary), ("tertiary", _tertiary)],
        gig_id=gig_id,
    )
