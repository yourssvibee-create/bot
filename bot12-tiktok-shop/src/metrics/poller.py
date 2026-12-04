"""Hourly metrics poll — update views/likes/comments/saves/link_clicks for
every bot12_posts row posted in the last 72h.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot12.metrics.poller")


def poll() -> dict[str, int]:
    rows = fetch_all(
        """
        SELECT id, video_id, platform, account_handle, platform_post_id, post_url
        FROM bot12_posts
        WHERE posted_at > NOW() - INTERVAL '72 hours'
          AND platform_post_id IS NOT NULL
        """
    )
    updated = 0
    for r in rows:
        m = _fetch_metrics(platform=r["platform"], account=r["account_handle"], post_id=r["platform_post_id"])
        if not m:
            continue
        execute(
            """
            UPDATE bot12_posts
            SET views = GREATEST(views, %s),
                likes = GREATEST(likes, %s),
                comments = GREATEST(comments, %s),
                saves = GREATEST(saves, %s),
                link_clicks = GREATEST(link_clicks, %s),
                last_metric_at = NOW()
            WHERE id = %s
            """,
            (
                int(m.get("views") or 0),
                int(m.get("likes") or 0),
                int(m.get("comments") or 0),
                int(m.get("saves") or 0),
                int(m.get("link_clicks") or 0),
                r["id"],
            ),
        )
        updated += 1
    log.info("metrics.poll: updated=%d", updated)
    return {"updated": updated}


def _fetch_metrics(*, platform: str, account: str, post_id: str) -> dict[str, Any] | None:
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return None
    try:
        if platform == "tiktok":
            from shared.playwright_base import tiktok_post_metrics  # type: ignore[import-not-found]
            session = load_session(platform="tiktok", account_tag=account)
            return tiktok_post_metrics(session=session, post_id=post_id)
        if platform == "ig_reels":
            from shared.playwright_base import ig_post_metrics  # type: ignore[import-not-found]
            session = load_session(platform="instagram", account_tag=account)
            return ig_post_metrics(session=session, post_id=post_id)
        if platform == "yt_shorts":
            from shared.playwright_base import yt_video_metrics  # type: ignore[import-not-found]
            return yt_video_metrics(video_id=post_id)
        if platform == "fb_reels":
            from shared.playwright_base import fb_reel_metrics  # type: ignore[import-not-found]
            return fb_reel_metrics(video_id=post_id)
    except ImportError:
        return None
    except Exception as e:  # noqa: BLE001
        log.warning("metrics %s/%s failed: %s", platform, post_id, e)
    return None
