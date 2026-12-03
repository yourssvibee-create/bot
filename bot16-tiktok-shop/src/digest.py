"""Weekly operator digest."""
from __future__ import annotations

from shared.db import fetch_all, fetch_one
from shared.logging import get_logger

from src import notify as _notify

log = get_logger("bot16.digest")


def weekly_digest() -> None:
    posts = fetch_one(
        """
        SELECT COUNT(*) AS c, COALESCE(SUM(views),0) AS v
        FROM bot16_posts WHERE posted_at > NOW() - INTERVAL '7 days'
        """
    )
    commission = fetch_one(
        """
        SELECT COALESCE(SUM(commission_amount),0) AS total,
               COUNT(*) AS n
        FROM bot16_commissions
        WHERE attributed_at > NOW() - INTERVAL '7 days' AND post_id IS NOT NULL
        """
    )
    top_videos = fetch_all(
        """
        SELECT po.post_url, po.views, po.likes, v.angle, p.title
        FROM bot16_posts po
        JOIN bot16_videos v ON v.id = po.video_id
        JOIN bot16_products p ON p.id = v.product_id
        WHERE po.posted_at > NOW() - INTERVAL '7 days'
        ORDER BY po.views DESC
        LIMIT 5
        """
    )
    lines = [
        "<b>[BOT16] Weekly digest</b>",
        f"Posts: {(posts or {}).get('c', 0)}  · total views: {int((posts or {}).get('v', 0)):,}",
        f"Commissions attributed: ${float((commission or {}).get('total', 0)):,.2f} "
        f"across {(commission or {}).get('n', 0)} orders",
        "",
        "<b>Top 5 posts this week:</b>",
    ]
    for v in top_videos:
        lines.append(f"• {int(v['views']):>7,} views · {v['angle']:<17} · {(v['title'] or '')[:40]}")
    _notify.notify("\n".join(lines))
