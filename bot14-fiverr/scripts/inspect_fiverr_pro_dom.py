"""Headed Playwright + Inspector session for extracting Fiverr Pro selectors.

Prereq:  poetry run python scripts/capture_fiverr_session.py  (once)

Run:     poetry run python scripts/inspect_fiverr_pro_dom.py --page create_gig
         poetry run python scripts/inspect_fiverr_pro_dom.py --page orders
         poetry run python scripts/inspect_fiverr_pro_dom.py --page inbox
         poetry run python scripts/inspect_fiverr_pro_dom.py --page dashboard

Opens pro.fiverr.com with the captured BUZZ BUILDER session, loads the
requested page, then drops into Playwright Inspector (page.pause()). Use
the Inspector's 'Pick locator' button to click real elements and copy
their selectors; paste them into src/fiverr/selectors.py under STEP1/STEP2/etc.

Nothing is submitted. Close the browser window when done.
"""
from __future__ import annotations

import argparse
import asyncio
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # noqa: F401 — fires require_bot_id
from shared.resilience import session_store

ACCOUNT_ID = "fiverr_pro_buzzbuilder"

PAGES = {
    "dashboard": "https://www.fiverr.com/users/{username}/seller_dashboard",
    "create_gig": "https://www.fiverr.com/users/{username}/manage_gigs/new",
    "manage_gigs": "https://www.fiverr.com/users/{username}/manage_gigs",
    "orders": "https://www.fiverr.com/users/{username}/manage_orders",
    "inbox": "https://www.fiverr.com/inbox",
}


PROFILE_DIR = Path.home() / ".bot_sessions" / "bot14" / "chrome_profile"


async def _inspect(page_key: str) -> None:
    from playwright.async_api import async_playwright  # local import

    # Guard: session must have been captured (DB row) even though we actually
    # drive the inspector via the persistent Chrome profile that captured it.
    sess = session_store.load(ACCOUNT_ID)
    if not sess:
        raise SystemExit(
            f"No session for {ACCOUNT_ID}. Run scripts/capture_fiverr_session.py first."
        )
    if not PROFILE_DIR.exists():
        raise SystemExit(
            f"Playwright profile not found at {PROFILE_DIR}. Run capture first."
        )

    url = PAGES[page_key]
    if "{username}" in url:
        import os
        uname = os.environ.get("BOT14_FIVERR_USERNAME", "").strip()
        if not uname:
            raise SystemExit("Set BOT14_FIVERR_USERNAME in env to inspect this page.")
        url = url.format(username=uname)

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            channel="chrome",
            headless=False,
            slow_mo=30,
            viewport={"width": 1440, "height": 900},
            args=["--disable-blink-features=AutomationControlled"],
        )
        await context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', { get: () => undefined });"
        )
        # Open our tab FIRST (so the browser keeps at least one open), then
        # close the restored tabs from the persistent profile.
        restored = list(context.pages)
        page = await context.new_page()
        for existing in restored:
            try:
                await existing.close()
            except Exception:
                pass
        print(f"Navigating → {url}")
        await page.goto(url, wait_until="domcontentloaded")
        # Confirm we're actually on the target, not redirected to login/about:blank.
        print(f"Landed at → {page.url}")
        print(
            "\n── Playwright Inspector will open. ──\n"
            "  1. Click 'Pick locator' in the Inspector.\n"
            "  2. Click real elements on the page.\n"
            "  3. Copy the suggested locator strings.\n"
            "  4. Paste them into src/fiverr/selectors.py.\n"
            "  5. Close the Inspector window to exit.\n"
        )
        await page.pause()
        await context.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", choices=list(PAGES), default="create_gig")
    args = ap.parse_args()
    asyncio.run(_inspect(args.page))
