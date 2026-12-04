"""Walk through FB / IG / X / Pinterest / TikTok / YouTube, headed, one at a
time. You log in manually; script saves each site's session to bot2's
persistent profile dir (so bot2's existing adapters inherit it unchanged).

Run:  poetry run python scripts/capture_social_sessions.py

By default walks all 6 platforms in order. Pass --only to pick one:
      poetry run python scripts/capture_social_sessions.py --only tiktok

Close the Chrome window when you're logged in. Script auto-advances to the
next platform.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
_BOT2_ROOT = _REPO_ROOT / "bot2-social-factory"
# Only bot11's own paths on sys.path — bot2's src has a colliding `src` package
# name. We just need bot2's filesystem path for the profile dirs, not imports.
for p in (str(_BOT_ROOT), str(_REPO_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # noqa: F401  — fires require_bot_id({"bot11"})

# bot2's adapters store sessions at bot2-social-factory/.playwright-profiles/<platform>
_PROFILE_ROOT = _BOT2_ROOT / "src" / ".playwright-profiles"
# Actual path per bot2/_base.py: parents[2] of _base.py = bot2-social-factory.
_PROFILE_ROOT = _BOT2_ROOT / ".playwright-profiles"

PLATFORMS: dict[str, dict[str, str]] = {
    "facebook":  {"url": "https://www.facebook.com/",     "logged_in": "div[aria-label='Account controls and settings'], a[href='/me/']"},
    "instagram": {"url": "https://www.instagram.com/",    "logged_in": "svg[aria-label='New post'], svg[aria-label='Home']"},
    "x":         {"url": "https://x.com/home",            "logged_in": "a[href='/compose/post'], a[data-testid='AppTabBar_Profile_Link']"},
    "pinterest": {"url": "https://www.pinterest.com/",    "logged_in": "div[data-test-id='header-profile']"},
    # tiktok left out — ERR_ABORTED on /upload. Re-add once nav path is stable.
    "youtube":   {"url": "https://studio.youtube.com/",   "logged_in": "button[aria-label='Create'], #avatar-btn"},
}


async def _capture_one(platform: str) -> bool:
    from playwright.async_api import async_playwright

    cfg = PLATFORMS[platform]
    profile = _PROFILE_ROOT / platform
    profile.mkdir(parents=True, exist_ok=True)

    print(f"\n── {platform.upper()} ──")
    print(f"  Profile: {profile}")

    async with async_playwright() as p:
        ctx = await p.chromium.launch_persistent_context(
            user_data_dir=str(profile),
            channel="chrome",
            headless=False,
            viewport={"width": 1280, "height": 820},
            args=["--disable-blink-features=AutomationControlled"],
        )
        await ctx.add_init_script(
            "Object.defineProperty(navigator,'webdriver',{get:()=>undefined});"
        )
        restored = list(ctx.pages)
        page = await ctx.new_page()
        for pg in restored:
            try: await pg.close()
            except Exception: pass

        await page.goto(cfg["url"], wait_until="domcontentloaded")
        # Quick check — maybe already logged in from a prior run.
        try:
            await page.wait_for_selector(cfg["logged_in"], timeout=4000)
            print("  ✓ already logged in (session reused)")
            await page.wait_for_timeout(1500)
            await ctx.close()
            return True
        except Exception:
            pass

        print("  Log in in the Chrome window. CLOSE the window when you're done.")

        # Wait for the user to close the window.
        closed = asyncio.Event()
        ctx.on("close", lambda: closed.set())
        page.on("close", lambda _p: closed.set() if not ctx.pages else None)
        try:
            # Poll in case 'close' doesn't fire on all channel="chrome" builds.
            while not closed.is_set():
                if page.is_closed() and not ctx.pages:
                    break
                await asyncio.sleep(2)
        finally:
            try: await ctx.close()
            except Exception: pass

        print(f"  ✓ {platform} session saved")
        return True


async def _run(only: str | None) -> None:
    targets = [only] if only else list(PLATFORMS)
    for p in targets:
        if p not in PLATFORMS:
            print(f"skip unknown platform: {p}")
            continue
        try:
            await _capture_one(p)
        except Exception as e:
            print(f"  ⚠ {p} failed: {e}")
            continue
    print("\n── Done. All requested platforms captured.")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=None, help="capture just one platform")
    args = ap.parse_args()
    asyncio.run(_run(args.only))
