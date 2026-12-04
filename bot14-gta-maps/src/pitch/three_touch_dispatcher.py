"""3-touch pitch dispatcher: Day 1 / Day 5 / Day 10, then 90-day cold.

Email is primary (Resend); Twitch Whisper is fallback. Personality collision
and budget are checked upstream; this module is a dumb scheduler.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from hashlib import sha256

import httpx

from shared.db import execute, fetch_all
from shared.outreach_optout import is_opted_out
from shared.logging import get_logger

from src import config as _cfg
from src.pitch import creator_pitch_generator as gen
from src.pitch import personality_assigner
from src.validators import anti_pillar_check
from src.cost import budget_enforcer

log = get_logger("bot14.pitch.three_touch")

_RESEND = "https://api.resend.com/emails"
_TOUCH_SPACING_DAYS = {1: 0, 2: 5, 3: 10}
_COLD_DAYS = 90


def _recent_content_for(creator: dict) -> list[dict]:
    """Pull last-7d public content refs from bot15/bot5 scrapers if available.

    Falls back to empty list — generator then returns SKIP.
    """
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=7)
    try:
        return fetch_all(
            """
            SELECT ts, title, url, kind
            FROM creator_recent_content
            WHERE creator_id = %s AND ts >= %s
            ORDER BY ts DESC LIMIT 12
            """,
            (creator["id"], cutoff),
        )
    except Exception:
        return []


def _due_touch(creator_id: str, map_id: str) -> int | None:
    rows = fetch_all(
        """
        SELECT touch_no, sent_at FROM bot14_pitch_touches
        WHERE creator_id = %s AND map_id = %s
        ORDER BY touch_no DESC
        """,
        (creator_id, map_id),
    )
    if not rows:
        return 1
    last = rows[0]
    if last["touch_no"] >= 3:
        return None  # sequence complete
    next_no = last["touch_no"] + 1
    gap = _TOUCH_SPACING_DAYS[next_no] - _TOUCH_SPACING_DAYS[last["touch_no"]]
    if datetime.now(tz=timezone.utc) - last["sent_at"] < timedelta(days=gap):
        return None
    return next_no


def _mark_cold_if_done(creator_id: str) -> None:
    rows = fetch_all(
        "SELECT MAX(touch_no) AS t, MAX(sent_at) AS s FROM bot14_pitch_touches "
        "WHERE creator_id = %s",
        (creator_id,),
    )
    if not rows:
        return
    r = rows[0]
    if r["t"] == 3 and r["s"]:
        execute(
            "UPDATE bot14_creators SET status = 'opted_out', last_pitched_at = NOW() "
            "WHERE id = %s AND status NOT IN ('replied','shouted_out')",
            (creator_id,),
        )


def dispatch_due(*, limit: int = 100) -> int:
    if not _cfg.pitch_live():
        log.info("pitch_live=false; skipping")
        return 0

    maps = fetch_all(
        "SELECT id, title, rsc_url, race_type, region FROM bot14_maps "
        "WHERE status = 'uploaded' ORDER BY uploaded_at DESC LIMIT 20"
    )
    if not maps:
        return 0

    creators = fetch_all(
        """
        SELECT id, platform, handle, display_name, contact_email, followers, primary_category
        FROM bot14_creators
        WHERE status IN ('new','ready','pitched','replied')
          AND (last_pitched_at IS NULL OR last_pitched_at < NOW() - INTERVAL '1 day')
        ORDER BY gta_relevance DESC LIMIT %s
        """,
        (limit,),
    )
    sent = 0
    for creator in creators:
        if is_opted_out(creator.get("contact_email") or creator["handle"]):
            continue
        for m in maps:
            if not budget_enforcer.can_spend_pitch():
                log.info("budget_hit")
                return sent
            personality = personality_assigner.assign(creator=creator, map_row=m)
            if not personality:
                continue
            touch = _due_touch(str(creator["id"]), str(m["id"]))
            if not touch:
                continue
            channel = "email" if (creator.get("contact_email") and _cfg.has_resend()) else "twitch_whisper"
            body = gen.generate_touch(
                creator=creator,
                map_row=m,
                personality=personality,
                recent_content=_recent_content_for(creator),
                touch_no=touch,
                channel=channel,
            )
            if body is None:
                break  # SKIP on no reference — do not retry other maps today
            if not anti_pillar_check.pitch_ok(body.body):
                log.warning("anti_pillar_reject", extra={"handle": creator.get("handle")})
                continue
            if _deliver(creator, body):
                _record(creator, m, body)
                budget_enforcer.record_pitch()
                sent += 1
            break
        _mark_cold_if_done(str(creator["id"]))
    return sent


def _deliver(creator: dict, body: gen.PitchBody) -> bool:
    if _cfg.dry_run():
        log.info("dry_run_pitch", extra={"handle": creator.get("handle"), "touch": body.touch_no})
        return True
    if body.channel == "email":
        try:
            r = httpx.post(
                _RESEND,
                headers={"Authorization": f"Bearer {_cfg.get('BOT14_RESEND_API_KEY', required=True)}"},
                json={
                    "from": _cfg.pitch_from(),
                    "to": [creator["contact_email"]],
                    "subject": body.subject,
                    "text": body.body,
                },
                timeout=30,
            )
            r.raise_for_status()
            return True
        except Exception as e:  # noqa: BLE001
            log.warning("resend_fail", extra={"err": str(e)[:200]})
            return False
    # Twitch whisper fallback — delegated to nodriver pool elsewhere; record attempt only.
    log.info("whisper_queued", extra={"handle": creator.get("handle")})
    return True


def _record(creator: dict, m: dict, body: gen.PitchBody) -> None:
    sha = sha256(body.body.encode()).hexdigest()[:16]
    execute(
        """
        INSERT INTO bot14_pitch_touches
          (creator_id, map_id, touch_no, channel, body_sha, reference_used)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT DO NOTHING
        """,
        (creator["id"], m["id"], body.touch_no, body.channel, sha, body.reference_used),
    )
    execute(
        "UPDATE bot14_creators SET last_pitched_at = NOW(), status = 'pitched' WHERE id = %s",
        (creator["id"],),
    )


__all__ = ["dispatch_due"]
