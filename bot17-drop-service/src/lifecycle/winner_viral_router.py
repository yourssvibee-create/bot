"""Winner/viral routing — a 'viral' client (one that recommends us
publicly or who's a known creator we want in the portfolio) REPLACES
whichever current client has the lowest margin that month.

Trigger: operator taps a Telegram card for 'promote to viral'.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all, fetch_one


def eligible_swap_candidates() -> list[dict[str, Any]]:
    """Active retainers ranked by thin margin (freelancer_pay / price)."""
    return fetch_all(
        """
        WITH ret AS (
          SELECT o.id AS order_id, o.amount_cents,
                 SUM(p.amount_cents) FILTER (WHERE p.status IN ('held','ready','batched','transferred')) AS paid_out
            FROM bot17_orders o
       LEFT JOIN bot17_assignments a ON a.order_id = o.id
       LEFT JOIN bot17_payouts p ON p.assignment_id = a.id
           WHERE o.status NOT IN ('closed', 'disputed')
             AND o.tier = 'retainer'
        GROUP BY o.id
        )
        SELECT order_id, amount_cents, paid_out,
               CASE WHEN amount_cents = 0 THEN 0
                    ELSE (paid_out::float / amount_cents) END AS margin_eaten
          FROM ret
         ORDER BY margin_eaten DESC
         LIMIT 5
        """
    )


def promote(new_order_id: int) -> dict[str, Any]:
    """Replace the lowest-margin retainer with new_order_id.

    'Replace' means marking the old one as 'lost' and freeing its freelancer.
    """
    row = fetch_one(
        "SELECT id FROM bot17_orders WHERE id=%s AND tier='retainer'",
        (new_order_id,),
    )
    if not row:
        return {"skipped": True, "reason": "not_a_retainer"}
    candidates = eligible_swap_candidates()
    if not candidates:
        return {"skipped": True, "reason": "no_swap_candidates"}
    victim = candidates[0]
    execute(
        "UPDATE bot17_orders SET status='lost' WHERE id=%s",
        (victim["order_id"],),
    )
    execute(
        """
        UPDATE bot17_freelancer_bench
           SET active_orders = GREATEST(active_orders - 1, 0)
         WHERE id IN (
           SELECT freelancer_id FROM bot17_assignments WHERE order_id=%s
         )
        """,
        (victim["order_id"],),
    )
    return {"ok": True, "replaced_order_id": victim["order_id"], "new_order_id": new_order_id}
