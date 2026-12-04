"""Bandcamp upload — no public API; drive logged-in dashboard."""
from __future__ import annotations

from pathlib import Path

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.upload.bandcamp")


def upload_to_bandcamp(track_id: str) -> bool:
    if not _cfg.upload_live():
        log.info("upload_live=false; skipping bandcamp %s", track_id)
        return False
    if not _cfg.has_bandcamp():
        log.warning("bandcamp session cookie missing")
        return False

    row = fetch_one(
        "SELECT title, description, audio_path FROM bot16_tracks WHERE id = %s",
        (track_id,),
    )
    if not row:
        return False
    audio = Path(row["audio_path"]) if row.get("audio_path") else None
    if not audio or not audio.exists():
        return False

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        log.warning("playwright not installed")
        return False

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(storage_state=_cfg.get("BOT16_BANDCAMP_SESSION") or "")
            page = ctx.new_page()
            band_id = _cfg.get("BOT16_BANDCAMP_BAND_ID") or ""
            page.goto(f"https://bandcamp.com/upload?from=tralbum_edit&band_id={band_id}")
            page.set_input_files("input[type=file]", str(audio))
            page.wait_for_selector("input[name='title']", timeout=30_000)
            page.fill("input[name='title']", row["title"])
            page.fill("textarea[name='about']", row.get("description") or "")
            page.click("button:has-text('Publish')")
            page.wait_for_url("**bandcamp.com/track/**", timeout=60_000)
            external_url = page.url
            ctx.close()
            browser.close()
    except Exception as e:  # noqa: BLE001
        log.error("bandcamp upload failed %s: %s", track_id, e)
        return False

    execute(
        """
        INSERT INTO bot16_uploads (track_id, marketplace, external_url, status)
        VALUES (%s, 'bandcamp', %s, 'live')
        """,
        (track_id, external_url),
    )
    return True
