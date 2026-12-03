"""Weekly Telegram digest — maps uploaded, pitches sent, shoutouts, pack sales."""
from __future__ import annotations

from datetime import date, timedelta

from shared.db import fetch_all, fetch_one
from shared.logging import get_logger

from src import notify

log = get_logger("bot18.digest")


def weekly_digest() -> None:
    today = date.today()
    week_ago = today - timedelta(days=7)

    uploaded = fetch_one(
        "SELECT COUNT(*) AS n FROM bot18_maps WHERE status = 'uploaded' AND uploaded_at >= %s",
        (week_ago,),
    )
    pitched = fetch_one(
        "SELECT COUNT(*) AS n FROM bot18_pitches WHERE sent_at >= %s", (week_ago,)
    )
    shouts = fetch_one(
        "SELECT COUNT(*) AS n FROM bot18_pitches WHERE shouted_out_url IS NOT NULL AND sent_at >= %s",
        (week_ago,),
    )
    pack = fetch_one(
        "SELECT COALESCE(SUM(gross_cents),0) AS g FROM bot18_pack_sales WHERE day >= %s",
        (week_ago,),
    )
    lines = [
        "<b>[BOT18] Weekly digest</b>",
        f"Maps uploaded (7d): {int((uploaded or {}).get('n') or 0)}",
        f"Pitches sent (7d): {int((pitched or {}).get('n') or 0)}",
        f"Shoutouts captured: {int((shouts or {}).get('n') or 0)}",
        f"Pack revenue (7d): ${(int((pack or {}).get('g') or 0)) / 100:,.2f}",
    ]
    notify.notify("\n".join(lines))
