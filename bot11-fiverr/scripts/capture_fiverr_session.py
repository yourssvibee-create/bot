"""One-time Fiverr Pro login to capture seller session cookies.

Opens a dedicated Playwright-managed Chrome profile (separate from your
regular Chrome — so Chrome being open doesn't matter). You log in once
inside the opened window; cookies are saved under 'fiverr_pro_buzzbuilder'.

Run:  poetry run python scripts/capture_fiverr_session.py
"""
from __future__ import annotations

import asyncio
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # noqa: F401 — fires require_bot_id({"bot11"})
from shared.resilience import session_store

PROFILE_DIR = Path.home() / ".bot_sessions" / "bot11" / "chrome_profile"


async def _capture() -> None:
    from playwright.async_api import async_playwright

    PROFILE_DIR.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        # Dedicated Playwright profile dir (isolated from your real Chrome
        # at AppData\Local\Google\Chrome\User Data). channel="chrome" uses
        # installed Chrome binary — real browser fingerprint PerimeterX
        # accepts, while staying off your main profile.
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            channel="chrome",
            headless=False,
            slow_mo=50,
            viewport={"width": 1440, "height": 900},
            args=[
                "--disable-blink-features=AutomationControlled",
            ],
        )
        await context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', { get: () => undefined });"
        )

        page = context.pages[0] if context.pages else await context.new_page()
        await page.goto("https://www.fiverr.com/login")
        print(
            "Chrome window opened. Log in to your Fiverr seller account.\n"
            "Complete 2FA if asked. Session saves as soon as you reach any logged-in page (up to 2 min).\n"
            "DO NOT close the window — it closes itself after saving."
        )
        # Wait for any URL that isn't the login/signup page. Covers Pro dashboard,
        # classic seller dashboard, manage_gigs, account-settings, /sellers/.../edit.
        await page.wait_for_url(
            lambda url: "fiverr.com" in url and "/login" not in url and "/signup" not in url,
            timeout=120_000,
        )
        # Small settle delay so post-login cookies (_fiverr_session_key etc.) are set.
        await page.wait_for_timeout(2000)
        cookies = await context.cookies()
        local_storage = await page.evaluate("() => JSON.stringify(localStorage)")
        session_store.save(
            account_id="fiverr_pro_buzzbuilder",
            cookies={"cookies": cookies, "local_storage": local_storage, "platform": "fiverr"},
            expires_at=datetime.now(timezone.utc) + timedelta(days=30),
        )
        print(
            "\n✓ Fiverr Pro session captured under account_id='fiverr_pro_buzzbuilder'. "
            "Expires in 30 days."
        )
        await context.close()


if __name__ == "__main__":
    asyncio.run(_capture())
