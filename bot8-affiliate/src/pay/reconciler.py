"""Monthly commission reconciler.

Flow:
  1. For the previous calendar month, pull per-affiliate attribution.
  2. Compute commission = paid_in_period_usd * commission_rate.
  3. Hard-check every row: must have >0 payments AND a Stripe Connect acct
     id. Otherwise skip + log a review row.
  4. Insert bot8_payouts rows, all `status='pending'`, grouped by batch_id.
  5. Send one Telegram batch card.
"""
from __future__ import annotations

import calendar
import uuid
from datetime import date, timedelta
from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg
from src import notify as _notify
from src.track.attribution import monthly_attribution

log = get_logger("bot8.pay.reconciler")


def reconcile_previous_month() -> dict[str, Any]:
    today = date.today()
    first_of_this = today.replace(day=1)
    last_month_end = first_of_this - timedelta(days=1)
    period_start = last_month_end.replace(day=1)
    period_end = first_of_this
    return reconcile(period_start=period_start, period_end=period_end)


def reconcile(*, period_start: date, period_end: date) -> dict[str, Any]:
    rows = monthly_attribution(period_start, period_end)
    batch_id = str(uuid.uuid4())
    rate = _cfg.commission_rate()
    affiliate_rows: list[dict[str, Any]] = []
    held: list[dict[str, Any]] = []
    total = 0.0

    for row in rows:
        paid = float(row.get("paid_in_period_usd") or 0)
        commission = round(paid * rate, 2)
        if commission <= 0:
            continue
        if not row.get("stripe_connect_account_id"):
            held.append({**row, "reason": "no_stripe_account"})
            continue
        existing = fetch_one(
            "SELECT 1 FROM bot8_payouts WHERE affiliate_id = %s AND period_start = %s AND period_end = %s",
            (row["affiliate_id"], period_start, period_end),
        )
        if existing:
            continue
        execute(
            """
            INSERT INTO bot8_payouts
              (affiliate_id, period_start, period_end, total_commission, status, batch_id)
            VALUES (%s, %s, %s, %s, 'pending', %s)
            """,
            (row["affiliate_id"], period_start, period_end, commission, batch_id),
        )
        affiliate_rows.append(
            {"email": row["email"], "amount": commission, "conversions": row["conversions"]}
        )
        total += commission

    if not affiliate_rows:
        log.info("reconcile %s-%s: nothing to pay", period_start, period_end)
        return {"batch_id": None, "total": 0.0, "count": 0, "held": held}

    _notify.send_payout_batch_card(
        batch_id,
        period=f"{period_start:%Y-%m}",
        total_usd=total,
        affiliate_rows=affiliate_rows,
    )
    log.info("reconcile %s-%s: batch %s, $%.2f across %d affiliates",
             period_start, period_end, batch_id, total, len(affiliate_rows))
    if held:
        _notify.notify(
            f"⚠ {len(held)} affiliates skipped (no Stripe account): "
            + ", ".join(h["email"] for h in held[:10])
        )
    return {"batch_id": batch_id, "total": total, "count": len(affiliate_rows), "held": held}
