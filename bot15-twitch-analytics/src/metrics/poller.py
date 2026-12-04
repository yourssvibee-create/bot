"""Poll Resend events (opens/clicks/bounces) + run Stripe reconcile.

Resend webhook integration is the production path; the API poll is a harness
so local runs can tick without a public URL.
"""
from __future__ import annotations

from datetime import date
from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src.subscribe import reconcile_subscriptions

log = get_logger("bot15.metrics.poller")


def poll() -> dict[str, Any]:
    sub_stats = reconcile_subscriptions()

    pitches = fetch_all(
        """
        SELECT
          COUNT(*) FILTER (WHERE DATE(sent_at) = CURRENT_DATE) AS sent_today,
          COUNT(*) FILTER (WHERE replied_at IS NOT NULL AND DATE(replied_at) = CURRENT_DATE) AS replies_today,
          COUNT(*) FILTER (WHERE bounced AND DATE(sent_at) = CURRENT_DATE) AS bounces_today
        FROM bot15_pitches
        """
    )
    row = pitches[0] if pitches else {}
    execute(
        """
        INSERT INTO bot15_metrics (day, pitches_sent, replies, churn)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (day) DO UPDATE SET pitches_sent = EXCLUDED.pitches_sent,
                                        replies = EXCLUDED.replies,
                                        churn = EXCLUDED.churn
        """,
        (date.today(), int(row.get("sent_today") or 0), int(row.get("replies_today") or 0),
         int(row.get("bounces_today") or 0)),
    )
    return {"subs": sub_stats, "pitches": dict(row)}
