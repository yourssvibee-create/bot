"""Weekly Telegram digest — gross revenue, top tracks, pending review backlog."""
from __future__ import annotations

from datetime import date, timedelta

from shared.db import fetch_all, fetch_one
from shared.logging import get_logger

from src import notify

log = get_logger("bot20.digest")


def weekly_digest() -> None:
    today = date.today()
    week_ago = today - timedelta(days=7)

    rev = fetch_one(
        "SELECT COALESCE(SUM(net_cents),0) AS net FROM bot20_royalties WHERE day BETWEEN %s AND %s",
        (week_ago, today),
    )
    net_week = (rev.get("net") or 0) / 100 if rev else 0

    pending_batches = fetch_all(
        "SELECT DATE(generated_at) AS d, COUNT(*) AS n FROM bot20_tracks "
        "WHERE status = 'pending' GROUP BY d ORDER BY d DESC LIMIT 5"
    )
    top = fetch_all(
        """
        SELECT t.title, SUM(r.net_cents) AS net
        FROM bot20_royalties r
        JOIN bot20_uploads u ON u.id = r.upload_id
        JOIN bot20_tracks t ON t.id = u.track_id
        WHERE r.day BETWEEN %s AND %s
        GROUP BY t.title ORDER BY net DESC LIMIT 5
        """,
        (week_ago, today),
    )
    lines = [
        "<b>[BOT20] Weekly digest</b>",
        f"Net royalties (7d): <b>${net_week:,.2f}</b>",
        f"Pending batches: " + ", ".join(f"{str(b['d'])}({int(b['n'])})" for b in pending_batches) or "(none)",
        "",
        "<b>Top tracks</b>",
    ]
    for t in top:
        lines.append(f"• {t['title']} — ${(int(t.get('net') or 0)) / 100:,.2f}")
    notify.notify("\n".join(lines))
