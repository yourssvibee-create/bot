"""Record client responses + decide revision vs close."""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one

from ..qa import revision_dispatcher


def record_response(assignment_id: int, response: str, notes: str | None = None) -> dict[str, Any]:
    """response ∈ {'approved', 'revision_requested'}."""
    row = fetch_one(
        """
        SELECT d.id AS delivery_id, d.client_drive_link, a.order_id
          FROM bot17_deliveries d
          JOIN bot17_assignments a ON a.id = d.assignment_id
         WHERE a.id = %s
        """,
        (assignment_id,),
    )
    if not row:
        raise ValueError(f"no delivery for assignment {assignment_id}")
    if response == "approved":
        execute(
            "UPDATE bot17_deliveries SET client_response='approved', closed_at=NOW() WHERE id=%s",
            (row["delivery_id"],),
        )
        execute("UPDATE bot17_orders SET status='closed' WHERE id=%s", (row["order_id"],))
        return {"closed": True}
    if response == "revision_requested":
        execute(
            "UPDATE bot17_deliveries SET client_response='revision_requested' WHERE id=%s",
            (row["delivery_id"],),
        )
        return revision_dispatcher.dispatch(
            assignment_id,
            notes or "Client requested revision — see delivery thread.",
            row["client_drive_link"] or "",
        )
    raise ValueError(f"unknown response: {response}")
