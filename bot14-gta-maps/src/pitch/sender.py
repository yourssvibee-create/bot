"""Pair every uploaded map with the top-N ready creators and send pitches.

One pitch per (creator, map) ever — the UNIQUE constraint on bot14_pitches
keeps us from spamming the same channel.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import httpx

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg, llm, notify

log = get_logger("bot14.pitch.sender")

_RESEND = "https://api.resend.com/emails"


def pitch_round(*, cap: int | None = None) -> int:
    if not _cfg.pitch_live():
        log.info("pitch_live=false; skipping")
        return 0

    maps = fetch_all(
        "SELECT id, title, rsc_url, race_type, region FROM bot14_maps "
        "WHERE status = 'uploaded' ORDER BY uploaded_at DESC LIMIT 20"
    )
    if not maps:
        return 0

    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=_cfg.pitch_every_days())
    creators = fetch_all(
        """
        SELECT id, platform, handle, display_name, contact_email
        FROM bot14_creators
        WHERE status IN ('new','ready','replied')
          AND (last_pitched_at IS NULL OR last_pitched_at < %s)
        ORDER BY gta_relevance DESC LIMIT %s
        """,
        (cutoff, cap or _cfg.creator_pitch_cap()),
    )
    sent = 0
    for creator in creators:
        map_row = _pick_unpitched_map(str(creator["id"]), maps)
        if not map_row:
            continue
        if _send(creator, map_row):
            sent += 1
    notify.notify(f"pitch round done: sent={sent} creators={len(creators)}")
    return sent


def _pick_unpitched_map(creator_id: str, maps: list[dict]) -> dict | None:
    for m in maps:
        existing = fetch_all(
            "SELECT 1 FROM bot14_pitches WHERE creator_id = %s AND map_id = %s",
            (creator_id, m["id"]),
        )
        if not existing:
            return m
    return None


def _send(creator: dict, map_row: dict) -> bool:
    if creator.get("contact_email") and _cfg.has_resend():
        return _send_email(creator, map_row)
    return _send_dm(creator, map_row)


def _send_email(creator: dict, map_row: dict) -> bool:
    prompt = (
        f"Write a 90-word pitch to {creator.get('display_name') or creator['handle']}, a "
        f"{creator['platform']} GTA creator, offering a custom race map. "
        f"Map: {map_row['title']} ({map_row['race_type']}, {map_row['region']}). "
        f"Link: {map_row['rsc_url']}. Tone: warm, fan-first. End with a soft 'open to stream it?' CTA."
    )
    body_text = llm.draft(prompt).text
    try:
        r = httpx.post(
            _RESEND,
            headers={"Authorization": f"Bearer {_cfg.get('BOT14_RESEND_API_KEY', required=True)}"},
            json={
                "from": _cfg.pitch_from(),
                "to": [creator["contact_email"]],
                "subject": f"Custom GTA race for you: {map_row['title']}",
                "text": body_text,
            },
            timeout=30,
        )
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001
        log.warning("resend failed %s: %s", creator["handle"], e)
        return False
    execute(
        """
        INSERT INTO bot14_pitches (creator_id, map_id, channel) VALUES (%s, %s, 'email')
        ON CONFLICT DO NOTHING
        """,
        (creator["id"], map_row["id"]),
    )
    execute(
        "UPDATE bot14_creators SET last_pitched_at = NOW(), status = 'pitched' WHERE id = %s",
        (creator["id"],),
    )
    return True


def _send_dm(creator: dict, map_row: dict) -> bool:
    try:
        from shared.browser_pool import launch_camoufox  # type: ignore[attr-defined]
    except Exception:  # noqa: BLE001
        return False
    log.debug("DM-dispatch pending for %s (%s)", creator["handle"], creator["platform"])
    # placeholder: platform-specific DM flow lives in bot15/bot5 adapters; we only record the attempt.
    execute(
        """
        INSERT INTO bot14_pitches (creator_id, map_id, channel) VALUES (%s, %s, %s)
        ON CONFLICT DO NOTHING
        """,
        (creator["id"], map_row["id"], f"{creator['platform']}_dm"),
    )
    return False
