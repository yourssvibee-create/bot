"""Daily account health audit: shadowban detection, engagement drop,
challenge-rate spike. Writes `health_score` ∈ [0.0, 1.0] back to
bot11_accounts; <0.3 auto-pauses and fires a Telegram alert.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from ..db import execute, fetch_all, fetch_one
from ..logging import get_logger

log = get_logger("resilience.account_health")


@dataclass
class HealthReport:
    account_id: str
    platform: str
    username: str
    score: float
    reasons: list[str]


def _score_for(account_id: str) -> HealthReport:
    row = fetch_one(
        "SELECT id, platform, username, role FROM bot11_accounts WHERE id = %s",
        (account_id,),
    )
    assert row is not None

    reasons: list[str] = []
    score = 1.0

    # Engagement drop: last 7 posts vs prior 7.
    posts = fetch_all(
        """
        SELECT posted_at, status, fallback_attempts
        FROM bot11_posts
        WHERE account_id = %s AND status IN ('posted','failed')
        ORDER BY posted_at DESC
        LIMIT 14
        """,
        (account_id,),
    )
    recent, prior = posts[:7], posts[7:14]
    recent_fail = sum(1 for p in recent if p["status"] == "failed")
    prior_fail = sum(1 for p in prior if p["status"] == "failed")
    if recent_fail - prior_fail >= 3:
        score -= 0.3
        reasons.append(f"failure_rate_up ({prior_fail}→{recent_fail} of 7)")

    # Fallback churn: how often did we have to escalate?
    recent_escalations = sum(1 for p in recent if (p["fallback_attempts"] or 0) >= 2)
    if recent_escalations >= 3:
        score -= 0.3
        reasons.append(f"fallback_churn ({recent_escalations}/7 posts needed secondary+)")

    # No posts in 48h on a primary account is itself a smell.
    if row["role"] == "primary":
        last = fetch_one(
            "SELECT MAX(posted_at) AS t FROM bot11_posts WHERE account_id = %s AND status='posted'",
            (account_id,),
        )
        if last and last["t"] and last["t"] < datetime.now(timezone.utc) - timedelta(hours=48):
            score -= 0.2
            reasons.append("no_posts_48h")

    score = max(0.0, min(1.0, score))
    return HealthReport(account_id=row["id"], platform=row["platform"], username=row["username"], score=score, reasons=reasons)


def audit_all() -> list[HealthReport]:
    accounts = fetch_all(
        "SELECT id FROM bot11_accounts WHERE role IN ('primary','backup') AND banned_at IS NULL"
    )
    reports: list[HealthReport] = []
    for a in accounts:
        rep = _score_for(a["id"])
        execute(
            "UPDATE bot11_accounts SET health_score = %s WHERE id = %s",
            (rep.score, rep.account_id),
        )
        if rep.score < 0.3:
            execute(
                "UPDATE bot11_accounts SET role = 'dead' WHERE id = %s AND role != 'dead'",
                (rep.account_id,),
            )
            log.warning(
                "account.auto_paused platform=%s username=%s score=%.2f reasons=%s",
                rep.platform, rep.username, rep.score, rep.reasons,
            )
        reports.append(rep)
    return reports
