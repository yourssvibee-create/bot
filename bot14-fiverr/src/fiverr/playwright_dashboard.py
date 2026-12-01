"""Fiverr seller dashboard automation via Playwright.

Requires a captured session from ``scripts/capture_fiverr_session.py``.
All DOM interactions use selectors from :mod:`src.fiverr.selectors` so
Fiverr UI updates localize to one file.

Entrypoints:
  - ``create_draft(spec)``  — sync wrapper used by the gig publisher
                              fallback path. Runs the full 6-step flow,
                              saves as draft unless BOT14_LISTING_PUBLISH
                              is true (then it publishes).
  - ``publish_draft(gig_fiverr_id)`` — sync wrapper that flips an existing
                              draft to live.

Both return ``{"gig_id": str, "url": str}`` on success and raise on
failure. Every exception leaves a screenshot in ``./output/fiverr_screens/``.
"""
from __future__ import annotations

import asyncio
import random
import re
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

from shared.logging import get_logger
from shared.resilience import device_profile, error_classifier, session_store
from shared.resilience.error_classifier import ErrorClass

from src import config as _cfg
from src.fiverr import selectors as S

log = get_logger("bot14.fiverr.playwright")

SCREENSHOT_DIR = Path("./output/fiverr_screens")
ACCOUNT_ID = "fiverr_primary"


# ─── Public dataclasses ──────────────────────────────────────────────────
@dataclass
class GigSpec:
    """Everything needed to drive the Create Gig flow."""
    title: str
    category: str
    subcategory: str
    tags: list[str]
    packages: dict[str, dict[str, Any]]  # {basic, standard, premium} -> {name, desc, delivery_days, revisions, price}
    description: str
    faqs: list[dict[str, str]]
    requirements: list[dict[str, Any]]
    image_paths: list[Path]
    service_type: Optional[str] = None
    video_path: Optional[Path] = None


@dataclass
class CreateResult:
    ok: bool
    gig_id: Optional[str] = None
    gig_url: Optional[str] = None
    error: Optional[str] = None
    error_class: Optional[ErrorClass] = None


# ─── Helpers ─────────────────────────────────────────────────────────────
def _fiverr_username() -> str:
    uname = _cfg.get("BOT14_FIVERR_USERNAME")
    if not uname or _cfg.is_placeholder(uname):
        raise RuntimeError("BOT14_FIVERR_USERNAME is not set in bot14-fiverr/.env")
    return uname


def _profile() -> dict[str, Any]:
    # Fiverr fraud models flag device rotation on a single seller account,
    # so this one is pinned (never randomized) via FIVERR_PRIMARY_PROFILE.
    return device_profile.FIVERR_PRIMARY_PROFILE


async def _human_delay(min_ms: int = 800, max_ms: int = 2500) -> None:
    await asyncio.sleep(random.uniform(min_ms, max_ms) / 1000)


async def _human_type(page, selector: str, text: str) -> None:
    await page.click(selector)
    for ch in text:
        await page.keyboard.type(ch, delay=random.uniform(30, 120))
        if random.random() < 0.05:
            await asyncio.sleep(random.uniform(0.2, 0.8))


async def _check_errors(page) -> Optional[ErrorClass]:
    if await page.locator(S.ERRORS["captcha_present"]).count() > 0:
        return ErrorClass.CAPTCHA
    if await page.locator(S.ERRORS["rate_limit_banner"]).count() > 0:
        return ErrorClass.RATE_LIMIT
    if page.url.endswith("/login") or await page.locator(S.ERRORS["auth_expired_link"]).count() > 0:
        return ErrorClass.AUTH_FAIL
    return None


async def _load_context(browser) -> Any:
    sess = session_store.load(ACCOUNT_ID)
    if not sess or not sess.get("cookies"):
        raise RuntimeError(
            "No Fiverr session for account 'fiverr_primary'. "
            "Run: poetry run python scripts/capture_fiverr_session.py"
        )
    prof = _profile()
    context = await browser.new_context(
        viewport=prof["viewport"],
        user_agent=prof["user_agent"],
        locale=prof["locale"],
        timezone_id=prof["timezone"],
    )
    await context.add_cookies(sess["cookies"])
    return context


async def _screenshot(page, label: str) -> Path:
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    shot = SCREENSHOT_DIR / f"fiverr_{label}_{int(time.time())}.png"
    try:
        await page.screenshot(path=str(shot), full_page=True)
    except Exception:
        pass
    return shot


# ─── Core async flow ─────────────────────────────────────────────────────
async def _create_gig_async(spec: GigSpec, publish: bool, headless: bool = True) -> CreateResult:
    from playwright.async_api import async_playwright  # type: ignore

    username = _fiverr_username()
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless, slow_mo=0 if headless else 50)
        try:
            context = await _load_context(browser)
            page = await context.new_page()

            await page.goto(S.CREATE_GIG_URL.format(username=username), wait_until="domcontentloaded")
            await _human_delay(1500, 3000)
            err = await _check_errors(page)
            if err:
                await _screenshot(page, f"preflight_{err.value}")
                return CreateResult(ok=False, error=f"preflight: {err.value}", error_class=err)

            # STEP 1 — Overview
            await _human_type(page, S.STEP1["title_input"], spec.title)
            await _human_delay()
            await page.click(S.STEP1["category_dropdown"])
            await _human_delay(400, 1200)
            await page.click(f'text="{spec.category}"')
            await _human_delay()
            await page.click(S.STEP1["subcategory_dropdown"])
            await _human_delay(400, 1200)
            await page.click(f'text="{spec.subcategory}"')
            await _human_delay()
            if spec.service_type:
                try:
                    await page.click(S.STEP1["service_type_dropdown"], timeout=3000)
                    await page.click(f'text="{spec.service_type}"')
                    await _human_delay()
                except Exception:
                    log.info("fiverr.step1.no_service_type_dropdown (ok)")
            for tag in spec.tags[:5]:
                await _human_type(page, S.STEP1["tag_input"], tag)
                await page.keyboard.press("Enter")
                await _human_delay(400, 900)
            await page.click(S.STEP1["save_continue_btn"])
            await page.wait_for_load_state("networkidle")
            await _screenshot(page, "step1_done")
            await _human_delay(2000, 4000)

            # STEP 2 — Pricing. Fiverr repeats the same selectors across the 3
            # tier columns; address them by nth(0|1|2).
            name_boxes = page.locator(S.STEP2["tier_name_textareas"])
            desc_boxes = page.locator(S.STEP2["tier_desc_textareas"])
            price_boxes = page.locator(S.STEP2["tier_price_inputs"])
            for i, tier in enumerate(("basic", "standard", "premium")):
                data = spec.packages[tier]
                await name_boxes.nth(i).fill(str(data["name"]))
                await _human_delay(300, 700)
                await desc_boxes.nth(i).fill(str(data["desc"]))
                await _human_delay(300, 700)
                await price_boxes.nth(i).fill(str(data["price"]))
                await _human_delay(300, 700)
                # Delivery + revisions are custom combo-boxes; click, pick option
                # matching the requested value (fall back to first visible option).
                try:
                    dd = page.locator(S.STEP2["tier_delivery_dropdown"]).nth(i)
                    await dd.click()
                    await _human_delay(400, 800)
                    tgt = page.locator(f'[role="option"]:has-text("{data["delivery_days"]} day")').first
                    await (tgt if await tgt.count() > 0 else page.locator('[role="option"]').first).click()
                except Exception:
                    log.info("fiverr.step2.delivery_dropdown_skip tier=%s", tier)
                try:
                    rr = page.locator(S.STEP2["tier_revisions_dropdown"]).nth(i)
                    await rr.click()
                    await _human_delay(400, 800)
                    await page.locator('[role="option"]').first.click()
                except Exception:
                    log.info("fiverr.step2.revisions_dropdown_skip tier=%s", tier)
                await _human_delay()
            await page.click(S.STEP2["save_continue_btn"])
            await page.wait_for_load_state("networkidle")
            await _screenshot(page, "step2_done")
            await _human_delay(2000, 4000)

            # STEP 3 — Description (Draft.js contenteditable) + FAQ
            editor = page.locator(S.STEP3["description_editor"]).first
            await editor.click()
            await _human_delay(300, 600)
            await page.keyboard.type(spec.description, delay=random.uniform(20, 50))
            await _human_delay()
            for faq in (spec.faqs or [])[:10]:
                await page.click(S.STEP3["faq_add_btn"])
                await _human_delay()
                await _human_type(page, S.STEP3["faq_question_input"], faq["question"])
                await _human_type(page, S.STEP3["faq_answer_textarea"], faq["answer"])
                await _human_delay()
            await page.click(S.STEP3["save_continue_btn"])
            await page.wait_for_load_state("networkidle")
            await _screenshot(page, "step3_done")
            await _human_delay(2000, 4000)

            # STEP 4 — Requirements
            for req in spec.requirements or []:
                await page.click(S.STEP4["requirement_add_btn"])
                await _human_delay()
                await _human_type(page, S.STEP4["requirement_text"], req["text"])
                if req.get("required", True):
                    try:
                        await page.check(S.STEP4["requirement_required_checkbox"])
                    except Exception:
                        pass
                await _human_delay()
            await page.click(S.STEP4["save_continue_btn"])
            await page.wait_for_load_state("networkidle")
            await _screenshot(page, "step4_done")
            await _human_delay(2000, 4000)

            # STEP 5 — Gallery
            for img_path in (spec.image_paths or [])[:3]:
                inp = await page.query_selector(S.STEP5["image_upload_input"])
                if inp is None:
                    log.warning("fiverr.step5.no_image_input")
                    break
                await inp.set_input_files(str(img_path))
                try:
                    await page.wait_for_selector(S.STEP5["upload_complete_marker"], timeout=60_000)
                except Exception:
                    await _human_delay(5000, 8000)  # fall back to a static pause
                await _human_delay(1500, 3000)
            if spec.video_path:
                vinp = await page.query_selector(S.STEP5["video_upload_input"])
                if vinp is not None:
                    await vinp.set_input_files(str(spec.video_path))
                    try:
                        await page.wait_for_selector(S.STEP5["video_upload_complete_marker"], timeout=180_000)
                    except Exception:
                        await _human_delay(8000, 12000)
                    await _human_delay(2000, 4000)
            await page.click(S.STEP5["save_continue_btn"])
            await page.wait_for_load_state("networkidle")
            await _screenshot(page, "step5_done")
            await _human_delay(2000, 4000)

            # STEP 6 — Publish or draft
            final_btn = S.STEP6["publish_btn"] if (publish and _cfg.listing_publish_enabled()) else S.STEP6["save_draft_btn"]
            await page.click(final_btn)
            await page.wait_for_load_state("networkidle")
            await _screenshot(page, "step6_done")
            await _human_delay(3000, 5000)

            match = re.search(S.SUCCESS["gig_url_pattern"], page.url)
            if match:
                return CreateResult(ok=True, gig_id=match.group("gig_id"), gig_url=page.url)
            return CreateResult(ok=False, error=f"gig_url_not_detected url={page.url}")

        except Exception as e:
            cls = error_classifier.classify(e)
            try:
                await _screenshot(page, f"exception_{cls.value}")  # type: ignore[name-defined]
            except Exception:
                pass
            log.warning("fiverr.create_gig.exception class=%s err=%s", cls.value, e)
            return CreateResult(ok=False, error=str(e)[:400], error_class=cls)
        finally:
            await browser.close()


async def _publish_draft_async(gig_fiverr_id: str, headless: bool = True) -> CreateResult:
    """Walk to the gig's edit page and click Publish. Guarded by listing_publish_enabled()."""
    from playwright.async_api import async_playwright  # type: ignore

    if not _cfg.listing_publish_enabled():
        return CreateResult(ok=False, error="BOT14_LISTING_PUBLISH not true; refusing publish")

    username = _fiverr_username()
    manage_url = S.MANAGE_GIGS_URL.format(username=username)
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        try:
            context = await _load_context(browser)
            page = await context.new_page()
            await page.goto(manage_url, wait_until="domcontentloaded")
            await _human_delay(1500, 3000)
            # Find the row for this gig id. Fiverr's manage page links to /gigs/<id>/edit.
            link = await page.query_selector(f'a[href*="/gigs/{gig_fiverr_id}"]')
            if not link:
                await _screenshot(page, f"publish_no_row_{gig_fiverr_id}")
                return CreateResult(ok=False, error=f"gig row {gig_fiverr_id} not found on manage page")
            await link.click()
            await page.wait_for_load_state("networkidle")
            # Navigate to final step via Fiverr's progress bar — fallback: click Publish wherever it appears.
            try:
                await page.click(S.STEP6["publish_btn"], timeout=10_000)
            except Exception:
                await _screenshot(page, f"publish_btn_missing_{gig_fiverr_id}")
                return CreateResult(ok=False, error="publish button not visible")
            await page.wait_for_load_state("networkidle")
            await _screenshot(page, f"publish_done_{gig_fiverr_id}")
            return CreateResult(ok=True, gig_id=gig_fiverr_id, gig_url=page.url)
        except Exception as e:
            cls = error_classifier.classify(e)
            return CreateResult(ok=False, error=str(e)[:400], error_class=cls)
        finally:
            await browser.close()


# ─── Sync wrappers (called by publisher / approval handler) ──────────────
def create_draft(spec, publish: bool = False, headless: bool = True) -> dict[str, Any]:
    """Create a Fiverr gig from a GigSpec-shaped object.

    Returns {"gig_id", "url"} on success, raises RuntimeError on failure.
    Accepts either a :class:`GigSpec` or a duck-typed object exposing the
    same attributes — so the existing ``gig_builder.publisher.publish``
    caller doesn't need to change.
    """
    gs = spec if isinstance(spec, GigSpec) else _coerce_spec(spec)
    result = asyncio.run(_create_gig_async(gs, publish=publish, headless=headless))
    if not result.ok:
        raise RuntimeError(f"fiverr.create_draft failed: {result.error}")
    return {"gig_id": result.gig_id, "url": result.gig_url}


def publish_draft(gig_fiverr_id: str, headless: bool = True) -> dict[str, Any]:
    result = asyncio.run(_publish_draft_async(gig_fiverr_id, headless=headless))
    if not result.ok:
        raise RuntimeError(f"fiverr.publish_draft failed: {result.error}")
    return {"gig_id": result.gig_id, "url": result.gig_url}


def _coerce_spec(spec_like: Any) -> GigSpec:
    """Adapt the spec_generator.GigSpec (or a dict) into our local GigSpec.

    Fills sensible defaults for the fields the upstream generator may not
    populate. Price fields on packages pass through unchanged.
    """
    def _attr(key: str, default: Any = None) -> Any:
        if isinstance(spec_like, dict):
            return spec_like.get(key, default)
        return getattr(spec_like, key, default)

    return GigSpec(
        title=str(_attr("title") or ""),
        category=str(_attr("category") or ""),
        subcategory=str(_attr("subcategory") or ""),
        service_type=_attr("service_type"),
        tags=list(_attr("tags") or []),
        packages=dict(_attr("packages") or {}),
        description=str(_attr("description_md") or _attr("description") or ""),
        faqs=list(_attr("faqs") or []),
        requirements=list(_attr("requirements") or []),
        image_paths=[Path(p) for p in (_attr("image_paths") or [])],
        video_path=Path(_attr("video_path")) if _attr("video_path") else None,
    )
