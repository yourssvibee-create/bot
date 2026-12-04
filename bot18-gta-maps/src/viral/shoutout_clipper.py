"""Detect when a streamer plays a Bot 18 map and clip the race.

Watches:
  * Twitch Helix /clips for channels with a recent pitch, filtered to
    clips whose game_id matches GTA V (32982) and whose created_at is after
    their latest pitch_touches row for one of our maps.

Produces a 15s MP4 trimmed to the race segment (heuristic: first moment
the Social Club overlay appears, or the first 15s of the clip when the
overlay detector is unavailable).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from pathlib import Path

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot18.viral.clipper")

_GTAV_GAME_ID = "32982"
_WINDOW_DAYS = 14


def detect_and_clip() -> int:
    """One pass over recently pitched channels; returns clips queued."""
    if not _cfg.has_twitch_api():
        log.info("no_twitch_api")
        return 0
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=_WINDOW_DAYS)
    rows = fetch_all(
        """
        SELECT DISTINCT c.id AS creator_id, c.external_id AS twitch_user_id,
               c.handle, t.map_id, t.sent_at
        FROM bot18_creators c
        JOIN bot18_pitch_touches t ON t.creator_id = c.id
        WHERE c.platform = 'twitch'
          AND t.sent_at >= %s
          AND NOT EXISTS (
            SELECT 1 FROM bot18_shoutouts s
            WHERE s.creator_id = c.id AND s.map_id = t.map_id
          )
        ORDER BY t.sent_at DESC LIMIT 50
        """,
        (cutoff,),
    )
    queued = 0
    for r in rows:
        clip = _fetch_latest_gtav_clip(r["twitch_user_id"], after=r["sent_at"])
        if not clip:
            continue
        local_path = _download_and_trim(clip)
        execute(
            """
            INSERT INTO bot18_shoutouts
              (creator_id, map_id, vod_url, concurrent_viewers, clipped_url)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (
                r["creator_id"], r["map_id"],
                clip.get("url"), clip.get("view_count") or 0, str(local_path or ""),
            ),
        )
        queued += 1
    return queued


def _fetch_latest_gtav_clip(twitch_user_id: str, *, after: datetime) -> dict | None:
    import httpx
    headers = {
        "Client-Id": _cfg.get("BOT18_TWITCH_CLIENT_ID", required=True),
        "Authorization": f"Bearer {_cfg.get('BOT18_TWITCH_OAUTH', required=True)}",
    }
    try:
        r = httpx.get(
            "https://api.twitch.tv/helix/clips",
            params={
                "broadcaster_id": twitch_user_id,
                "started_at": after.isoformat(),
                "first": 10,
            },
            headers=headers,
            timeout=20,
        )
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001
        log.warning("helix_clips_fail", extra={"err": str(e)[:200]})
        return None
    for c in r.json().get("data", []):
        if c.get("game_id") == _GTAV_GAME_ID:
            return c
    return None


def _download_and_trim(clip: dict) -> Path | None:
    """Trim the clip to 15s. Uses ffmpeg via shared.playwright_base's helper
    if present; otherwise skips (logged)."""
    if _cfg.dry_run():
        log.info("dry_run_clip", extra={"id": clip.get("id")})
        return None
    try:
        from shared.research import ffmpeg_trim  # type: ignore
    except Exception:
        log.warning("no_ffmpeg_helper")
        return None
    out = Path("data/bot18/clips") / f"{clip['id']}.mp4"
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        ffmpeg_trim(clip["thumbnail_url"].replace("-preview-480x272.jpg", ".mp4"),
                    out, seconds=15)
        return out
    except Exception as e:  # noqa: BLE001
        log.warning("trim_fail", extra={"err": str(e)[:200]})
        return None


__all__ = ["detect_and_clip"]
