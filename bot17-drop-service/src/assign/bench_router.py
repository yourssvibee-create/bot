"""Freelancer assignment router.

Rules (locked):
  - Only freelancers on the allowlist (bot17_freelancer_bench)
  - pass_rate >= 80% over last 10 orders (anyone below is auto-removed)
  - FIFO by last_assigned_at within the eligible pool for the role
  - Deadline computed from tier: starter=3d, retainer=2d per video
"""
from __future__ import annotations

import datetime as dt
from typing import Any, Optional

from shared.db import execute, fetch_all, fetch_one


ROLE_BY_SERVICE = {
    ("video_editing", "starter"): "video_editor_long",
    ("video_editing", "retainer"): "video_editor_long",
    ("ugc", "starter"): "ugc_specialist",
    ("ugc", "retainer"): "ugc_specialist",
}

DEADLINE_HOURS = {
    ("video_editing", "starter"): 72,
    ("video_editing", "retainer"): 48,
    ("ugc", "starter"): 72,
    ("ugc", "retainer"): 48,
}

MIN_PASS_RATE = 80.0


def eligible(role: str) -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT * FROM bot17_freelancer_bench
         WHERE role = %s AND status = 'available' AND pass_rate >= %s
         ORDER BY COALESCE(last_assigned_at, '1970-01-01') ASC, pass_rate DESC
        """,
        (role, MIN_PASS_RATE),
    )


def assign(order_id: int) -> Optional[dict[str, Any]]:
    """Create a bot17_assignments row for the next eligible freelancer."""
    order = fetch_one(
        "SELECT id, service, tier, status FROM bot17_orders WHERE id=%s",
        (order_id,),
    )
    if not order:
        raise ValueError(f"order {order_id} not found")
    if order["status"] != "briefed":
        return {"skipped": True, "reason": f"status={order['status']}"}
    role = ROLE_BY_SERVICE.get((order["service"], order["tier"]))
    if role is None:
        return {"skipped": True, "reason": "no_role_mapping"}
    pool = eligible(role)
    if not pool:
        return {"skipped": True, "reason": "no_eligible_freelancers"}
    freelancer = pool[0]
    deadline = dt.datetime.utcnow() + dt.timedelta(
        hours=DEADLINE_HOURS.get((order["service"], order["tier"]), 72)
    )
    row = fetch_one(
        """
        INSERT INTO bot17_assignments (order_id, freelancer_id, deadline)
        VALUES (%s, %s, %s)
        RETURNING id
        """,
        (order_id, freelancer["id"], deadline),
    )
    execute(
        """
        UPDATE bot17_freelancer_bench
           SET last_assigned_at = NOW(), active_orders = active_orders + 1
         WHERE id = %s
        """,
        (freelancer["id"],),
    )
    execute("UPDATE bot17_orders SET status='assigned' WHERE id=%s", (order_id,))
    return {"ok": True, "assignment_id": row["id"], "freelancer_id": freelancer["id"], "deadline": deadline.isoformat()}


def enforce_pass_rate_removal() -> list[int]:
    """Set status=removed for anyone below MIN_PASS_RATE."""
    rows = fetch_all(
        "SELECT id FROM bot17_freelancer_bench WHERE pass_rate < %s AND status != 'removed'",
        (MIN_PASS_RATE,),
    )
    for row in rows:
        execute("UPDATE bot17_freelancer_bench SET status='removed' WHERE id=%s", (row["id"],))
    return [r["id"] for r in rows]
