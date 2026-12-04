"""Backup reassignment — triggered when the primary declines or misses the
accept window (4 hours after assignment)."""
from __future__ import annotations

import datetime as dt
from typing import Any

from shared.db import execute, fetch_all, fetch_one

from . import bench_router


def _mark_declined(assignment_id: int) -> None:
    row = fetch_one(
        "SELECT freelancer_id FROM bot17_assignments WHERE id=%s",
        (assignment_id,),
    )
    if not row:
        return
    execute(
        "UPDATE bot17_assignments SET status='declined', declined_at=NOW() WHERE id=%s",
        (assignment_id,),
    )
    execute(
        "UPDATE bot17_freelancer_bench SET active_orders = GREATEST(active_orders - 1, 0) WHERE id=%s",
        (row["freelancer_id"],),
    )


def sweep_stale_pending(max_wait_hours: int = 4) -> list[dict[str, Any]]:
    """Find assignments pending > max_wait_hours and reassign them."""
    cutoff = dt.datetime.utcnow() - dt.timedelta(hours=max_wait_hours)
    stale = fetch_all(
        """
        SELECT id, order_id
          FROM bot17_assignments
         WHERE status = 'pending'
           AND assigned_at < %s
        """,
        (cutoff,),
    )
    results = []
    for row in stale:
        _mark_declined(row["id"])
        execute("UPDATE bot17_orders SET status='briefed' WHERE id=%s", (row["order_id"],))
        new = bench_router.assign(row["order_id"])
        results.append({"old_assignment_id": row["id"], "new": new})
    return results
