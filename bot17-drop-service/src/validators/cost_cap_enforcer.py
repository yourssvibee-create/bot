"""Enforce $100/month operational cost ceiling (excl. freelancer payouts).

Tracks Groq + Resend + Apollo spend via shared.caps.record / shared.caps.today_total.
Auto-pauses outbound dispatch once the month-to-date spend >= ceiling.
"""
from __future__ import annotations

import datetime as dt

from shared.db import fetch_one

from .. import config


def month_to_date_usd() -> float:
    """Sum of cost_usd in shared caps table for bot17 this calendar month."""
    row = fetch_one(
        """
        SELECT COALESCE(SUM(cost_usd), 0)::float AS spent
          FROM shared_cost_ledger
         WHERE bot_id = 'bot17'
           AND charged_at >= date_trunc('month', NOW())
        """
    )
    return float((row or {}).get("spent") or 0.0)


def allowed() -> tuple[bool, float, float]:
    budget = float(config.monthly_budget_usd())
    spent = month_to_date_usd()
    return (spent < budget, spent, budget)


def assert_ok() -> None:
    ok, spent, budget = allowed()
    if not ok:
        raise PermissionError(
            f"Bot 17 monthly budget exhausted: ${spent:.2f} / ${budget:.2f}. "
            "Dispatch paused until next month or manual override."
        )
