"""One-time Fiverr login to capture seller session cookies.

Run:  poetry run python scripts/capture_fiverr_session.py

Opens a visible Playwright browser. You log in manually (including 2FA).
On successful login (dashboard URL reached), cookies + localStorage are
encrypted via shared.resilience.session_store and saved under the
account_id 'fiverr_primary'. Session is valid 30 days.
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

from src import config as _cfg  # fires require_bot_id({"bot14"})
from shared.resilience import session_store


async def _capture() -> None:
    from playwright.async_api import async_playwright  # local import so missing dep is clearer

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False, slow_mo=50)
        context = await browser.new_context(
            viewport={"width": 1440, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"
            ),
        )
        page = await context.new_page()
        await page.goto("https://www.fiverr.com/login")
        print("Log in to Fiverr. Session captures automatically after you reach the seller dashboard (up to 5 min).")
        await page.wait_for_url("**/seller_dashboard**", timeout=300_000)
        cookies = await context.cookies()
        local_storage = await page.evaluate("() => JSON.stringify(localStorage)")
        session_store.save(
            account_id="fiverr_primary",
            cookies={"cookies": cookies, "local_storage": local_storage, "platform": "fiverr"},
            expires_at=datetime.now(timezone.utc) + timedelta(days=30),
        )
        print("✓ Session captured. Expires in 30 days.")
        await browser.close()


if __name__ == "__main__":
    asyncio.run(_capture())
