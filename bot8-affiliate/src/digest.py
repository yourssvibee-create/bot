"""Weekly digests — operator Telegram summary + per-affiliate email with
leaderboard, earnings, and 1 new ready-to-post asset.
"""
from __future__ import annotations

from shared.db import fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg
from src import notify as _notify
from src.llm import LLMError, draft

log = get_logger("bot8.digest")


def weekly_operator_digest() -> None:
    new_signups = fetch_one(
        "SELECT COUNT(*) AS c FROM bot8_affiliates WHERE onboarded_at > NOW() - INTERVAL '7 days'"
    )
    top = fetch_all(
        """
        SELECT a.email, COUNT(c.id) AS conv,
               COALESCE(SUM(c.monthly_amount) FILTER (WHERE c.is_still_subscribed), 0) AS mrr
        FROM bot8_affiliates a
        LEFT JOIN bot8_conversions c ON c.affiliate_id = a.id
        GROUP BY a.id, a.email
        ORDER BY mrr DESC
        LIMIT 5
        """
    )
    dormant = fetch_one(
        "SELECT COUNT(*) AS c FROM bot8_affiliates WHERE status = 'dormant'"
    )
    lines = [
        "<b>[BOT8] Weekly digest</b>",
        f"New affiliates this week: <b>{(new_signups or {}).get('c', 0)}</b>",
        f"Dormant: {(dormant or {}).get('c', 0)}",
        "",
        "<b>Top 5 by MRR:</b>",
    ]
    for r in top:
        lines.append(f"• {r['email'][:30]:<30} {int(r['conv']):>3} conv · ${float(r['mrr']):>7.2f} MRR")
    _notify.notify("\n".join(lines))


def weekly_affiliate_digest() -> None:
    try:
        from shared.email import send  # type: ignore[import-not-found]
    except Exception as e:  # noqa: BLE001
        log.warning("shared.email missing — affiliate digest skipped: %s", e)
        return
    affiliates = fetch_all(
        "SELECT id, email, tracking_code FROM bot8_affiliates WHERE status = 'active'"
    )
    for a in affiliates:
        stats = fetch_one(
            """
            SELECT COUNT(id) AS conv,
                   COALESCE(SUM(monthly_amount) FILTER (WHERE is_still_subscribed), 0) AS mrr
            FROM bot8_conversions WHERE affiliate_id = %s
            """,
            (a["id"],),
        ) or {}
        tip = _weekly_tip()
        body = (
            f"Hey — here's where you're at this week:\n\n"
            f"- Active referrals: **{int(stats.get('conv') or 0)}**\n"
            f"- Current MRR: **${float(stats.get('mrr') or 0):.2f}**\n"
            f"- Your link: https://ominvo.com?ref={a['tracking_code']}\n\n"
            f"**One thing to try this week:**\n{tip}\n\n"
            f"Dashboard: {_cfg.affiliate_dashboard_url()}\n\n"
            "— Ominvo Partners"
        )
        try:
            send(to=a["email"], subject="Your Ominvo partner week · what's working",
                 markdown=body, from_name="Ominvo Partners")
        except Exception as e:  # noqa: BLE001
            log.warning("digest mail to %s failed: %s", a["email"], e)


def _weekly_tip() -> str:
    try:
        d = draft(
            "Write ONE short (under 300 chars) concrete marketing idea an affiliate "
            "for a Google-reviews SaaS could post this week. Specific format, specific "
            "angle. No fluff. No preamble.",
            prefer="groq",
        )
        return d.text.strip()
    except LLMError:
        return (
            "Reply to a tweet asking 'how do I get more Google reviews?' with a 2-line "
            "answer + your link. Search for that question on X right now and you'll find "
            "5-10 threads to reply under."
        )
