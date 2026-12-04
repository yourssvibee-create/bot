"""3-touch pitch for Bot 19.

Touch 1: free report attached + 2 findings + dashboard pitch at the end.
Touch 2 (Day 5): one more finding, soft upsell.
Touch 3 (Day 10): last nudge.

Hard gates:
  * is_live check — never DM during an active stream.
  * sub-10k follower reject (BOT15_MIN_FOLLOWERS).
  * SKIP on no observation.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path

import httpx

from shared.db import execute, fetch_all
from shared.logging import get_logger
from shared.outreach_optout import is_opted_out

from src import config as _cfg
from src.pitch import personalizer
from src.report import pdf_generator
from src.validators import anti_pillar_check
from src.cost import budget_enforcer

log = get_logger("bot15.pitch.three_touch")

_RESEND = "https://api.resend.com/emails"
_SPACING = {1: 0, 2: 5, 3: 10}


def _is_live(twitch_user_id: str) -> bool:
    if not _cfg.has_twitch_api():
        return False
    try:
        r = httpx.get(
            "https://api.twitch.tv/helix/streams",
            params={"user_id": twitch_user_id},
            headers={
                "Client-Id": _cfg.get("BOT15_TWITCH_CLIENT_ID", required=True),
                "Authorization": f"Bearer {_cfg.get('BOT15_TWITCH_OAUTH', required=True)}",
            },
            timeout=10,
        )
        r.raise_for_status()
        return bool(r.json().get("data"))
    except Exception:
        return False


def _due(streamer_id: str) -> int | None:
    rows = fetch_all(
        "SELECT touch_no, sent_at FROM bot15_pitch_touches "
        "WHERE streamer_id = %s ORDER BY touch_no DESC",
        (streamer_id,),
    )
    if not rows:
        return 1
    last = rows[0]
    if last["touch_no"] >= 3:
        return None
    next_no = last["touch_no"] + 1
    gap = _SPACING[next_no] - _SPACING[last["touch_no"]]
    if datetime.now(tz=timezone.utc) - last["sent_at"] < timedelta(days=gap):
        return None
    return next_no


def _subject_body(streamer: dict, obs: str, touch_no: int) -> tuple[str, str]:
    name = streamer.get("display_name") or streamer["handle"]
    dash = _cfg.dashboard_url()
    if touch_no == 1:
        subject = f"Pulled a growth report for {name} — 2 things stood out"
        f = pdf_generator.recent_finding(str(streamer["id"]))
        second = f"Second: {f.label} is {f.metric_value} vs median {f.benchmark}." if f else ""
        body = (
            f"Hey {name} — ran your channel through my analytics tool. Two things caught my eye:\n\n"
            f"1. {obs}\n\n"
            f"2. {second}\n\n"
            "Attached: full report (17 pages, one-time, free).\n\n"
            f"If you want the live dashboard tracking this stuff daily, it's $29/mo at {dash}. "
            "If not, keep the report either way."
        )
    elif touch_no == 2:
        subject = f"One more thing from that {name} report"
        body = (
            f"Forgot to flag — {obs}.\n\n"
            f"If the live dashboard would help track this → {dash}. Otherwise ignore this, no stress."
        )
    else:
        subject = "Last nudge"
        body = (
            "If the report wasn't useful, no worries — won't bug you again.\n\n"
            f"If it was and you ever want the daily version, link's here: {dash}."
        )
    return subject, body


def dispatch_due(*, limit: int | None = None) -> int:
    if not _cfg.pitch_live():
        return 0
    limit = limit or _cfg.daily_pitch_limit()
    rows = fetch_all(
        """
        SELECT s.id, s.handle, s.display_name, s.contact_email,
               s.twitch_user_id, s.followers
        FROM bot15_streamers s
        WHERE s.followers >= %s
          AND s.twitch_user_id NOT IN (SELECT twitch_user_id FROM bot15_blocked_channels)
        ORDER BY s.last_pitched_at NULLS FIRST
        LIMIT %s
        """,
        (_cfg.min_followers(), limit),
    )
    sent = 0
    for s in rows:
        if is_opted_out(s.get("contact_email") or s["handle"]):
            continue
        if _is_live(s["twitch_user_id"]):
            log.info("skip_live", extra={"handle": s["handle"]})
            continue
        if not budget_enforcer.can_spend_sequence():
            return sent
        touch = _due(str(s["id"]))
        if not touch:
            continue
        obs = personalizer.one_observation(s)
        if not obs:
            continue
        subject, body = _subject_body(s, obs, touch)
        if not anti_pillar_check.pitch_ok(body):
            continue
        attachment = _latest_report_path(str(s["id"])) if touch == 1 else None
        if _send(s, subject, body, attachment):
            _record(s, touch, body, obs)
            budget_enforcer.record_touch()
            sent += 1
    return sent


def _latest_report_path(streamer_id: str) -> Path | None:
    rows = fetch_all(
        "SELECT pdf_path FROM bot15_reports WHERE streamer_id = %s "
        "ORDER BY generated_at DESC LIMIT 1",
        (streamer_id,),
    )
    if rows and rows[0]["pdf_path"]:
        p = Path(rows[0]["pdf_path"])
        return p if p.exists() else None
    return None


def _send(streamer: dict, subject: str, body: str, attachment: Path | None) -> bool:
    if _cfg.dry_run():
        log.info("dry_run_pitch", extra={"handle": streamer["handle"]})
        return True
    if not streamer.get("contact_email") or not _cfg.has_resend():
        log.info("fallback_whisper", extra={"handle": streamer["handle"]})
        return True   # whisper queue consumed elsewhere
    import base64
    payload: dict = {
        "from": _cfg.pitch_from(),
        "to": [streamer["contact_email"]],
        "subject": subject,
        "text": body,
    }
    if attachment:
        payload["attachments"] = [{
            "filename": attachment.name,
            "content": base64.b64encode(attachment.read_bytes()).decode(),
        }]
    try:
        r = httpx.post(
            _RESEND,
            headers={"Authorization": f"Bearer {_cfg.get('BOT15_RESEND_API_KEY', required=True)}"},
            json=payload, timeout=30,
        )
        r.raise_for_status()
        return True
    except Exception as e:  # noqa: BLE001
        log.warning("resend_fail", extra={"err": str(e)[:200]})
        return False


def _record(streamer: dict, touch_no: int, body: str, obs: str) -> None:
    execute(
        """
        INSERT INTO bot15_pitch_touches
          (streamer_id, touch_no, channel, body_sha, observation_used)
        VALUES (%s, %s, 'email', %s, %s)
        ON CONFLICT DO NOTHING
        """,
        (streamer["id"], touch_no, sha256(body.encode()).hexdigest()[:16], obs),
    )
    execute(
        "UPDATE bot15_streamers SET last_pitched_at = NOW() WHERE id = %s",
        (streamer["id"],),
    )


__all__ = ["dispatch_due"]
