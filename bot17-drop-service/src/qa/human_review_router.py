"""Route ambiguous QA results to the Telegram review queue."""
from __future__ import annotations

import json
from typing import Any

from shared.db import execute, fetch_all, fetch_one

from .. import notify


def enqueue(assignment_id: int, groq_confidence: int, drive_link: str, context: dict[str, Any]) -> None:
    execute(
        """
        INSERT INTO bot17_review_queue (item_type, item_id, groq_confidence, context_json)
        VALUES ('qa', %s, %s, %s)
        """,
        (assignment_id, groq_confidence, json.dumps(context)),
    )
    notify.qa_review_card(assignment_id, groq_confidence, drive_link)


def resolve(review_id: int, decision: str) -> None:
    """Admin tap pass/fail from Telegram handler calls this."""
    row = fetch_one(
        "SELECT item_id FROM bot17_review_queue WHERE id=%s",
        (review_id,),
    )
    if not row:
        return
    assignment_id = row["item_id"]
    execute(
        """
        UPDATE bot17_review_queue
           SET resolved_at = NOW(), admin_decision = %s
         WHERE id = %s
        """,
        (decision, review_id),
    )
    execute(
        "UPDATE bot17_qa_results SET human_reviewed_at=NOW(), human_decision=%s WHERE assignment_id=%s",
        (decision, assignment_id),
    )
    if decision == "pass":
        execute(
            "UPDATE bot17_orders SET status='delivered' WHERE id=(SELECT order_id FROM bot17_assignments WHERE id=%s)",
            (assignment_id,),
        )
    else:
        execute(
            "UPDATE bot17_assignments SET status='rejected' WHERE id=%s",
            (assignment_id,),
        )


def pending() -> list[dict[str, Any]]:
    return fetch_all(
        "SELECT id, item_id, groq_confidence, created_at FROM bot17_review_queue WHERE resolved_at IS NULL ORDER BY created_at ASC"
    )
