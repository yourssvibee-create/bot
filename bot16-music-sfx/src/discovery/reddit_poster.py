"""Reddit discovery for Bot 20 — 1 post / sub / week, Bandcamp link only."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.discovery.reddit")

_SUBS = ("GameAudio", "WeAreTheMusicMakers", "royaltyfreemusic")
_COOLDOWN_DAYS = 7


def _due_subs() -> list[str]:
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=_COOLDOWN_DAYS)
    out: list[str] = []
    for s in _SUBS:
        rows = fetch_all(
            "SELECT MAX(posted_at) AS p FROM bot16_subreddit_posts WHERE subreddit = %s",
            (s,),
        )
        last = rows[0]["p"] if rows else None
        if not last or last < cutoff:
            out.append(s)
    return out


def _latest_live_pack() -> dict | None:
    rows = fetch_all(
        """
        SELECT id, title, mood, use_case, gumroad_url
        FROM bot16_packs
        WHERE status = 'live' AND gumroad_url IS NOT NULL
        ORDER BY created_at DESC LIMIT 1
        """
    )
    return rows[0] if rows else None


def post_round() -> int:
    if not _cfg.upload_live():
        return 0
    pack = _latest_live_pack()
    if not pack:
        return 0
    bandcamp_url = _bandcamp_url_for(pack["id"])
    if not bandcamp_url:
        log.info("no_bandcamp_url")
        return 0
    posted = 0
    for sub in _due_subs():
        title = f"Made this {pack['mood']} {pack['use_case']} music, royalty-free, free for personal use"
        if _submit(sub, title, bandcamp_url):
            execute(
                "INSERT INTO bot16_subreddit_posts (subreddit, pack_id) VALUES (%s, %s)",
                (sub, pack["id"]),
            )
            posted += 1
    return posted


def _bandcamp_url_for(pack_id: str) -> str | None:
    rows = fetch_all(
        """
        SELECT l.external_url FROM bot16_track_listings l
        WHERE l.marketplace = 'bandcamp' AND l.status = 'live'
          AND l.track_id = ANY (
            SELECT jsonb_array_elements_text(track_ids_jsonb)::uuid FROM bot16_packs WHERE id = %s
          )
        LIMIT 1
        """,
        (pack_id,),
    )
    return rows[0]["external_url"] if rows else None


def _submit(sub: str, title: str, bandcamp_url: str) -> bool:
    if _cfg.dry_run():
        log.info("dry_run_reddit", extra={"sub": sub, "title": title})
        return True
    try:
        from shared.research import reddit_submit  # type: ignore
    except Exception:
        log.warning("no_reddit_adapter")
        return False
    try:
        reddit_submit(subreddit=sub, title=title, url=bandcamp_url)
        return True
    except Exception as e:  # noqa: BLE001
        log.warning("reddit_fail", extra={"sub": sub, "err": str(e)[:200]})
        return False


__all__ = ["post_round"]
