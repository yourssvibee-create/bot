"""Poll YouTube Data API for views/likes/retention of uploaded videos.

Writes one row per poll to bot5_metrics. Run every hour via GHA cron.
"""
from __future__ import annotations

import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config as _cfg  # noqa: F401
from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot5.metrics_poll")


def poll_once() -> int:
    rows = fetch_all(
        """
        SELECT u.id, u.external_id, n.slug
        FROM bot5_uploads u
        JOIN bot5_renders r ON r.id = u.render_id
        JOIN bot5_scripts s ON s.id = r.script_id
        JOIN bot5_topics  t ON t.id = s.topic_id
        JOIN bot5_niches  n ON n.id = t.niche_id
        WHERE u.status = 'uploaded' AND u.platform = 'youtube' AND u.external_id IS NOT NULL
        """
    )
    polled = 0
    for row in rows:
        try:
            views, likes, comments = _fetch_yt_stats(row["slug"], row["external_id"])
            execute(
                "INSERT INTO bot5_metrics (upload_id, views, likes, comments) VALUES (%s, %s, %s, %s)",
                (row["id"], views, likes, comments),
            )
            polled += 1
        except Exception as e:  # noqa: BLE001
            log.warning("poll failed for %s: %s", row["external_id"], e)
    log.info("polled %d uploads", polled)
    return polled


def _fetch_yt_stats(niche_slug: str, video_id: str) -> tuple[int, int, int]:
    from src.publish.yt_upload import _service

    svc = _service(niche_slug)
    r = svc.videos().list(part="statistics", id=video_id).execute()
    items = r.get("items", [])
    if not items:
        return 0, 0, 0
    st = items[0]["statistics"]
    return int(st.get("viewCount", 0)), int(st.get("likeCount", 0)), int(st.get("commentCount", 0))


if __name__ == "__main__":
    poll_once()
