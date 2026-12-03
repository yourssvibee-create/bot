"""Attribution reconciler — joins bot8_conversions × bot8_payments by
ominvo_customer_id to produce monthly MRR-attributable totals per
affiliate. Used by the monthly reconciler.
"""
from __future__ import annotations

from datetime import date

from shared.db import fetch_all
from shared.logging import get_logger

log = get_logger("bot8.track.attribution")


def monthly_attribution(period_start: date, period_end: date) -> list[dict]:
    """Returns per-affiliate rows:
      affiliate_id, email, stripe_connect_account_id,
      mrr_usd, conversions, paid_in_period_usd
    """
    rows = fetch_all(
        """
        SELECT
          a.id                         AS affiliate_id,
          a.email                      AS email,
          a.stripe_connect_account_id  AS stripe_connect_account_id,
          COUNT(DISTINCT c.id)         AS conversions,
          COALESCE(SUM(p.amount_usd), 0) AS paid_in_period_usd,
          COALESCE(SUM(c.monthly_amount) FILTER (WHERE c.is_still_subscribed), 0) AS mrr_usd
        FROM bot8_affiliates a
        LEFT JOIN bot8_conversions c
          ON c.affiliate_id = a.id
        LEFT JOIN bot8_payments p
          ON p.ominvo_customer_id = c.ominvo_customer_id
         AND p.paid_at >= %s
         AND p.paid_at <  %s
        WHERE a.status IN ('active', 'dormant')
        GROUP BY a.id, a.email, a.stripe_connect_account_id
        HAVING COUNT(DISTINCT c.id) > 0
        """,
        (period_start, period_end),
    )
    return [dict(r) for r in rows]
