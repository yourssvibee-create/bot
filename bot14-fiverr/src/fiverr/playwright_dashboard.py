"""Playwright fallback for Fiverr seller dashboard.

Used when the API path is unavailable or a specific action (gig edit,
draft creation) has no API equivalent. Takes a screenshot of every page
step and uploads to GHA artifacts (via the workflow's upload-artifact).
"""
from __future__ import annotations

from pathlib import Path
from typing import Any, Optional

from shared.logging import get_logger

log = get_logger("bot14.fiverr.playwright")

SCREENSHOT_DIR = Path("./output/fiverr_screens")


def create_draft(spec) -> dict[str, Any]:
    """Create a Fiverr gig draft matching `spec`. Returns {gig_id, url}
    on success; raises on failure. This is a scaffolded entry point —
    the actual page interactions depend on Fiverr's current DOM and
    are implemented when the seller account is approved."""
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    try:
        from playwright.sync_api import sync_playwright  # type: ignore
    except ImportError as e:
        raise RuntimeError("playwright not installed; run: pip install playwright && playwright install chromium") from e

    log.info("fiverr.pw.create_draft title=%s", spec.title[:80])

    # Real impl would:
    # 1. Launch chromium with stealth + bot14 session cookies from shared.resilience.session_store
    # 2. Navigate to /users/<seller>/manage_gigs -> Create Gig
    # 3. Fill overview (title, category, tags) + pricing (3 packages) + description + FAQ
    # 4. Upload portfolio media from the gig's output/ dir
    # 5. Save as draft — do NOT click Publish (BOT14_LISTING_PUBLISH guard elsewhere)
    # 6. Screenshot every step; return the created draft's URL.

    raise RuntimeError("playwright fiverr flow scaffolded; needs live Fiverr seller session to implement")


def publish_draft(gig_fiverr_id: str) -> dict[str, Any]:
    """Flip a saved draft to live. Called by approval_handler only after
    BOTH BOT14_LISTING_PUBLISH=true AND a Telegram approve tap."""
    log.info("fiverr.pw.publish fiverr_gig=%s", gig_fiverr_id)
    raise RuntimeError("publish flow scaffolded; needs live Fiverr seller session")
