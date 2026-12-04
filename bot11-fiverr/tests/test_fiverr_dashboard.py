"""Smoke tests for the Fiverr dashboard automation.

The two live tests are marked ``fiverr`` and skipped unless a captured
session plus BOT11_FIVERR_USERNAME are available in the environment —
so CI runs the import-only check and local runs can opt in to the
real browser flow.
"""
from __future__ import annotations

import os
from pathlib import Path

import pytest

from src.fiverr import selectors as S
from src.fiverr.playwright_dashboard import GigSpec, create_draft  # noqa: F401


def _session_ready() -> bool:
    try:
        from shared.resilience import session_store
    except Exception:
        return False
    try:
        sess = session_store.load("fiverr_primary")
    except Exception:
        return False
    return bool(sess and sess.get("cookies") and os.environ.get("BOT11_FIVERR_USERNAME"))


def test_selectors_shape():
    assert S.STEP1["title_input"]
    assert S.STEP1["category_dropdown"]
    assert "tier_name_textareas" in S.STEP2
    assert "tier_price_inputs" in S.STEP2
    assert "save_continue_btn" in S.STEP2
    assert "description_editor" in S.STEP3
    assert "image_upload_input" in S.STEP5
    assert S.STEP6["save_draft_btn"]
    assert "Publish Gig" in S.STEP6["publish_btn"]


def test_gigspec_dataclass_roundtrip():
    spec = GigSpec(
        title="I will write 5 SEO blog posts",
        category="Writing & Translation",
        subcategory="Articles & Blog Posts",
        tags=["seo", "blog", "content", "tech", "writing"],
        packages={
            "basic":    {"name": "Starter", "desc": "1 x 500 words", "delivery_days": 3, "revisions": 1, "price": 25},
            "standard": {"name": "Growth",  "desc": "3 x 800 words", "delivery_days": 5, "revisions": 2, "price": 75},
            "premium":  {"name": "Pro",     "desc": "5 x 1200 words",  "delivery_days": 7, "revisions": 3, "price": 150},
        },
        description="Full SEO blog writing service.",
        faqs=[{"question": "Images?", "answer": "Writing only."}],
        requirements=[{"text": "Target keyword", "required": True}],
        image_paths=[Path("tests/fixtures/placeholder.png")],
    )
    assert spec.packages["premium"]["price"] == 150


@pytest.mark.skipif(not _session_ready(), reason="no captured Fiverr session + username; see scripts/capture_fiverr_session.py")
def test_session_loaded_live():
    """Smoke: can we open the Fiverr seller dashboard with the captured session?"""
    import asyncio

    from src.fiverr.playwright_dashboard import _load_context  # type: ignore[attr-defined]
    from src.fiverr import selectors as S  # noqa

    async def _run():
        from playwright.async_api import async_playwright  # type: ignore

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            try:
                ctx = await _load_context(browser)
                page = await ctx.new_page()
                uname = os.environ["BOT11_FIVERR_USERNAME"]
                await page.goto(S.SELLER_DASHBOARD_URL.format(username=uname))
                assert "seller_dashboard" in page.url, f"not logged in (url={page.url}); rerun capture"
            finally:
                await browser.close()

    asyncio.run(_run())
