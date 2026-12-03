"""Twitch Whisper DM fallback via nodriver (shared browser_pool).

Twitch has no public API for sending DMs — we drive the logged-in web UI.
Kill-switched behind BOT19_PITCH_LIVE and only reached when email is missing.
"""
from __future__ import annotations

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg, notify

log = get_logger("bot19.pitch.dm")


def send_dm_pitch(report_id: str) -> bool:
    if not _cfg.pitch_live():
        log.info("pitch_live=false; skipping DM %s", report_id)
        return False

    row = fetch_one(
        """
        SELECT r.id AS rid, r.pitch_draft, s.id AS sid, s.login, s.display_name
        FROM bot19_reports r
        JOIN bot19_streamers s ON s.id = r.streamer_id
        WHERE r.id = %s AND r.status = 'approved'
        """,
        (report_id,),
    )
    if not row:
        return False

    try:
        from shared.browser_pool import launch_camoufox  # type: ignore[attr-defined]
    except Exception as e:  # noqa: BLE001
        log.warning("browser_pool unavailable: %s", e)
        return False

    draft_text = _wrap_dm(row.get("pitch_draft") or "", _cfg.dashboard_url())
    try:
        with launch_camoufox(profile="bot19_twitch") as browser:
            page = browser.new_page()
            page.goto("https://www.twitch.tv/messages/inbox")
            # NOTE: this flow depends on the operator being logged in. If the session cookie is
            # missing we bail rather than prompting.
            if "login" in page.url:
                log.warning("not logged into twitch; aborting DM %s", report_id)
                return False
            page.goto(f"https://www.twitch.tv/{row['login']}")
            # click the ••• menu → Whisper → textarea
            page.locator("button[aria-label*='More']").first.click()
            page.get_by_text("Whisper", exact=False).click()
            page.locator("textarea").fill(draft_text)
            page.keyboard.press("Enter")
    except Exception as e:  # noqa: BLE001
        log.error("twitch DM failed for %s: %s", row.get("login"), e)
        return False

    execute(
        "INSERT INTO bot19_pitches (streamer_id, report_id, channel) VALUES (%s, %s, 'twitch_dm')",
        (row["sid"], row["rid"]),
    )
    execute("UPDATE bot19_reports SET status = 'sent' WHERE id = %s", (report_id,))
    execute(
        "UPDATE bot19_streamers SET status = 'pitched' WHERE id = %s AND status IN ('new','enriched')",
        (row["sid"],),
    )
    notify.notify(f"💬 DM sent → {row.get('display_name')}")
    return True


def _wrap_dm(pitch: str, dashboard_url: str) -> str:
    return f"{pitch.strip()}\n\nFree report attached via email on request. Dashboard: {dashboard_url}"
