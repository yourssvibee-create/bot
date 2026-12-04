"""AudioJungle contributor upload — API isn't public, so we drive the dashboard via Playwright.

The function mints an `uploads` row synchronously; downstream polling resolves
`live` vs `rejected` after Envato review.
"""
from __future__ import annotations

from pathlib import Path

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.upload.audiojungle")


def upload_to_audiojungle(track_id: str) -> bool:
    if not _cfg.upload_live():
        log.info("upload_live=false; skipping audiojungle %s", track_id)
        return False
    if not _cfg.has_audiojungle():
        log.warning("audiojungle session cookie missing")
        return False

    row = fetch_one(
        "SELECT id, title, description, tags_jsonb, audio_path FROM bot16_tracks WHERE id = %s",
        (track_id,),
    )
    if not row:
        return False
    audio = Path(row["audio_path"]) if row.get("audio_path") else None
    if not audio or not audio.exists():
        log.warning("audio file missing %s", audio)
        return False

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        log.warning("playwright not installed")
        return False

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            ctx = browser.new_context(storage_state=_cfg.get("BOT16_AUDIOJUNGLE_SESSION") or "")
            page = ctx.new_page()
            page.goto("https://audiojungle.net/dashboard/upload")
            # audiojungle uses a multi-step wizard; selectors below are best-effort.
            page.set_input_files("input[type=file]", str(audio))
            page.wait_for_selector("input[name='name']", timeout=30_000)
            page.fill("input[name='name']", row["title"])
            page.fill("textarea[name='description']", row.get("description") or "")
            tags = ((row.get("tags_jsonb") or {}).get("keywords") or [])
            page.fill("input[name='tags']", ", ".join(tags))
            page.click("button[type=submit]")
            page.wait_for_url("**/dashboard/portfolio**", timeout=60_000)
            # grab the new item URL
            external_url = page.url
            ctx.close()
            browser.close()
    except Exception as e:  # noqa: BLE001
        log.error("audiojungle upload failed %s: %s", track_id, e)
        return False

    execute(
        """
        INSERT INTO bot16_uploads (track_id, marketplace, external_url, status)
        VALUES (%s, 'audiojungle', %s, 'pending')
        """,
        (track_id, external_url),
    )
    execute("UPDATE bot16_tracks SET status = 'uploaded' WHERE id = %s", (track_id,))
    return True
