"""Outreach phase — rate-limited DM dispatch via Bot 2 sessions.

Public entry: queue_batch() picks the next N queued/follow-up-due prospects,
drafts a per-prospect DM, enqueues an outreach row + sends a Telegram
approval card. Actual send happens only on Telegram tap via approval_handler.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot8.outreach")


def queue_batch(size: int | None = None) -> dict[str, int]:
    """Draft + send approval cards for the next batch."""
    from . import dm_personalizer
    from src import notify

    size = size or _cfg.outreach_batch_size()
    due = _due_prospects(size)
    drafted = 0
    for row in due:
        touch = _next_touch_number(row["id"])
        if touch > 3:
            continue
        try:
            msg = dm_personalizer.compose(dict(row), touch=touch)
        except Exception as e:  # noqa: BLE001
            log.warning("compose failed for %s: %s", row["id"], e)
            continue
        oid = _insert_outreach(prospect_id=row["id"], platform=row["platform"], touch=touch, message=msg)
        if not oid:
            continue
        try:
            notify.send_dm_card(
                oid,
                platform=row["platform"],
                handle=row["handle"],
                followers=int(row.get("follower_count") or 0),
                score=int(row.get("score") or 0),
                touch=touch,
                message=msg,
                profile_url=row.get("profile_url") or "",
            )
        except Exception as e:  # noqa: BLE001
            log.warning("tg card failed for %s: %s", oid, e)
        drafted += 1
    log.info("outreach.queue_batch: drafted=%d", drafted)
    return {"drafted": drafted}


def _due_prospects(size: int) -> list[dict[str, Any]]:
    """Queued prospects whose last touch is older than the cadence spec,
    and who haven't gone through all 3 touches or converted."""
    cadence = _cfg.touch_cadence_days()
    return fetch_all(
        """
        WITH last_touch AS (
          SELECT prospect_id, MAX(COALESCE(sent_at, drafted_at)) AS last_at,
                 COUNT(*) AS touch_count
          FROM bot8_outreach
          GROUP BY prospect_id
        )
        SELECT p.*,
               COALESCE(lt.touch_count, 0) AS touches,
               lt.last_at
        FROM bot8_prospects p
        LEFT JOIN last_touch lt ON lt.prospect_id = p.id
        WHERE p.status IN ('queued', 'contacted')
          AND COALESCE(lt.touch_count, 0) < 3
          AND NOT EXISTS (
            SELECT 1 FROM bot8_outreach o
            WHERE o.prospect_id = p.id
              AND o.reply_classification IN ('yes', 'no')
          )
          AND (
            lt.last_at IS NULL
            OR (lt.touch_count = 1 AND lt.last_at < NOW() - make_interval(days => %s))
            OR (lt.touch_count = 2 AND lt.last_at < NOW() - make_interval(days => %s))
          )
        ORDER BY p.score DESC NULLS LAST, p.scraped_at DESC
        LIMIT %s
        """,
        (cadence[1], cadence[2], size),
    )


def _next_touch_number(prospect_id: str) -> int:
    row = fetch_one(
        "SELECT COALESCE(MAX(touch_number), 0) AS t FROM bot8_outreach WHERE prospect_id = %s",
        (prospect_id,),
    )
    return int((row or {}).get("t", 0)) + 1


def _insert_outreach(*, prospect_id: str, platform: str, touch: int, message: str) -> str | None:
    row = fetch_one(
        """
        INSERT INTO bot8_outreach(prospect_id, platform, touch_number, message, drafted_at)
        VALUES (%s, %s, %s, %s, NOW())
        RETURNING id
        """,
        (prospect_id, platform, touch, message),
    )
    return str(row["id"]) if row else None
