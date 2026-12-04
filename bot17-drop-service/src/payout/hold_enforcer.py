"""7-day hold enforcer. Runs on every payout-poller tick."""
from __future__ import annotations

import datetime as dt
from typing import Any

from shared.db import execute, fetch_all, fetch_one

from .. import config


def enqueue_for_closed_assignment(assignment_id: int) -> dict[str, Any]:
    """Create a 'held' bot17_payouts row with hold_until = now + hold_days."""
    row = fetch_one(
        """
        SELECT a.id, a.freelancer_id, o.service, o.tier, o.amount_cents
          FROM bot17_assignments a
          JOIN bot17_orders o ON o.id = a.order_id
         WHERE a.id = %s
        """,
        (assignment_id,),
    )
    if not row:
        raise ValueError(f"assignment {assignment_id} not found")
    hold_until = dt.datetime.utcnow() + dt.timedelta(days=config.payout_hold_days())
    # Freelancer share: operator sets rate_card per hire; default 35% of order.
    bench = fetch_one(
        "SELECT rate_card FROM bot17_freelancer_bench WHERE id=%s",
        (row["freelancer_id"],),
    )
    share = 0.35
    if bench and bench["rate_card"]:
        rc = bench["rate_card"]
        key = f"{row['service']}_{row['tier']}_share"
        if isinstance(rc, dict) and key in rc:
            share = float(rc[key])
    amount_cents = int(row["amount_cents"] * share)
    inserted = fetch_one(
        """
        INSERT INTO bot17_payouts (assignment_id, freelancer_id, amount_cents, hold_until)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (assignment_id) DO NOTHING
        RETURNING id
        """,
        (assignment_id, row["freelancer_id"], amount_cents, hold_until),
    )
    return {"payout_id": inserted["id"] if inserted else None, "hold_until": hold_until.isoformat()}


def promote_ready() -> list[int]:
    """Move held payouts past their hold_until to status='ready'."""
    rows = fetch_all(
        "SELECT id FROM bot17_payouts WHERE status='held' AND hold_until <= NOW()",
    )
    for r in rows:
        execute("UPDATE bot17_payouts SET status='ready' WHERE id=%s", (r["id"],))
    return [r["id"] for r in rows]
