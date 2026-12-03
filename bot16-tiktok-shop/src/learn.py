"""Winner amplifier + loser killer.

Daily loop:
  - Loser kill: any product whose videos all have < 500 views after
    `loser_kill_days` days → status='killed', no more generation.
  - Winner amplify: any product with ≥1 video over 50k views in last 7 days
    → re-queue for 3 new angles (different hooks).
"""
from __future__ import annotations

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src import notify as _notify

log = get_logger("bot16.learn")


def run() -> dict[str, int]:
    killed = fetch_all(
        """
        WITH stale AS (
          SELECT p.id, p.title FROM bot16_products p
          WHERE p.status IN ('generating', 'posted')
            AND p.selected_at < NOW() - make_interval(days => %s)
            AND NOT EXISTS (
              SELECT 1 FROM bot16_posts po
              JOIN bot16_videos v ON v.id = po.video_id
              WHERE v.product_id = p.id AND po.views >= 500
            )
        )
        UPDATE bot16_products
        SET status = 'killed', killed_at = NOW()
        WHERE id IN (SELECT id FROM stale)
        RETURNING id, title
        """,
        (_cfg.loser_kill_days(),),
    )

    winners = fetch_all(
        """
        SELECT DISTINCT p.id, p.title, MAX(po.views) AS top_views
        FROM bot16_products p
        JOIN bot16_videos v ON v.product_id = p.id
        JOIN bot16_posts po ON po.video_id = v.id
        WHERE po.posted_at > NOW() - INTERVAL '7 days'
          AND po.views >= 50000
          AND p.status != 'killed'
        GROUP BY p.id, p.title
        LIMIT 10
        """
    )
    amplified = 0
    for w in winners:
        n = execute(
            "UPDATE bot16_products SET status = 'queued' WHERE id = %s AND status = 'posted'",
            (w["id"],),
        )
        amplified += int(n or 0)

    if killed:
        _notify.notify(f"🪦 killed {len(killed)} stale products")
    if amplified:
        _notify.notify(f"🚀 re-queued {amplified} winners for new variants")
    log.info("learn: killed=%d amplified=%d", len(killed), amplified)
    return {"killed": len(killed), "amplified": amplified}
