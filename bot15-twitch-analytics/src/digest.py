"""Weekly Telegram digest — MRR, active subs, pitch-conversion, top-performing niches."""
from __future__ import annotations

from datetime import date, timedelta

from shared.db import fetch_all, fetch_one
from shared.logging import get_logger

from src import notify

log = get_logger("bot15.digest")


def weekly_digest() -> None:
    today = date.today()
    week_ago = today - timedelta(days=7)

    latest = fetch_one(
        "SELECT active_subs, mrr_cents FROM bot15_metrics ORDER BY day DESC LIMIT 1"
    )
    week = fetch_all(
        """
        SELECT SUM(pitches_sent) AS sent, SUM(replies) AS replies,
               SUM(signups) AS signups, SUM(churn) AS churn
        FROM bot15_metrics WHERE day BETWEEN %s AND %s
        """,
        (week_ago, today),
    )
    w = week[0] if week else {}
    mrr = (latest.get("mrr_cents") or 0) / 100 if latest else 0
    lines = [
        "<b>[BOT15] Weekly digest</b>",
        f"Active subs: <b>{int((latest or {}).get('active_subs') or 0)}</b>",
        f"MRR: <b>${mrr:,.0f}</b>",
        f"Pitches sent (7d): {int(w.get('sent') or 0)}",
        f"Replies (7d): {int(w.get('replies') or 0)}",
        f"Signups (7d): {int(w.get('signups') or 0)}",
        f"Churn (7d): {int(w.get('churn') or 0)}",
    ]
    notify.notify("\n".join(lines))
