"""Camoufox Rockstar Social Club publisher.

socialclub.rockstargames.com is the single hardest anti-bot in the fleet;
every session reuse, every mouse movement matters. We fall back to a dry-run
log line when `upload_live` is False.
"""
from __future__ import annotations

import time
from pathlib import Path

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg, notify

log = get_logger("bot18.upload.rockstar")


def upload_approved(limit: int = 5) -> int:
    if not _cfg.upload_live():
        log.info("upload_live=false; skipping rockstar upload")
        return 0
    if not _cfg.has_rsc_session():
        log.warning("rockstar session cookie missing")
        return 0
    rows = fetch_all(
        "SELECT id, title, json_path FROM bot18_maps WHERE status = 'approved' "
        "ORDER BY approved_at ASC LIMIT %s",
        (limit,),
    )
    done = 0
    for r in rows:
        if _upload_one(str(r["id"]), r["title"], r["json_path"]):
            done += 1
    return done


def _upload_one(map_id: str, title: str, json_path: str | None) -> bool:
    if not json_path or not Path(json_path).exists():
        log.warning("json missing for map %s", map_id)
        return False

    try:
        from shared.browser_pool import launch_camoufox  # type: ignore[attr-defined]
    except Exception as e:  # noqa: BLE001
        log.warning("browser_pool unavailable (%s); skipping", e)
        return False

    try:
        with launch_camoufox(profile="bot18_rockstar") as browser:
            page = browser.new_page()
            page.goto("https://socialclub.rockstargames.com/games/gtav/pc/jobs/createjob")
            if "login" in page.url or "SignIn" in page.url:
                log.warning("rsc not logged in; aborting %s", map_id)
                return False
            page.get_by_role("button", name="Import").click()
            page.set_input_files("input[type=file]", json_path)
            page.wait_for_selector("input[name='title']", timeout=30_000)
            page.fill("input[name='title']", title)
            page.get_by_role("button", name="Publish").click()
            page.wait_for_url("**/jobs/preview**", timeout=120_000)
            time.sleep(2)
            rsc_url = page.url
    except Exception as e:  # noqa: BLE001
        log.error("rockstar upload failed %s: %s", map_id, e)
        return False

    execute(
        "UPDATE bot18_maps SET status = 'uploaded', rsc_url = %s, uploaded_at = NOW() WHERE id = %s",
        (rsc_url, map_id),
    )
    notify.notify(f"🏁 uploaded map <b>{title}</b> → {rsc_url}")
    return True
