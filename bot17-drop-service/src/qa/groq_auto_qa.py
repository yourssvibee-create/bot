"""Automated QA via LLM.

Groq (via shared.llm) receives: the brief text + a short description of the
delivered file(s) (filename, size, duration if video, resolution). It returns
a confidence 0-100 and a notes string.

>= auto_pass_threshold  → auto-pass to client
>= human_review_threshold → human review queue
< human_review_threshold → auto-reject, send revision notes back
"""
from __future__ import annotations

import asyncio
import json
from typing import Any

from pydantic import BaseModel, Field

from shared.db import execute, fetch_one
from shared.llm.router import score_json

from .. import config


class QAScore(BaseModel):
    confidence: int = Field(ge=0, le=100)
    notes: str = ""
    revision_notes: str = ""


SYSTEM = (
    "You are a strict QA reviewer. Given the production brief and a "
    "structured description of the delivered files, return JSON: "
    '{"confidence": 0-100, "notes": "...", "revision_notes": "..."}. '
    "Score low if: files miss resolution/duration spec, captions missing "
    "where required, brand colors off, obvious AI slop artifacts, "
    "wrong number of deliverables. Only fill revision_notes when "
    "confidence < 90."
)


async def _score_async(payload: dict[str, Any]) -> QAScore:
    return await score_json(SYSTEM, json.dumps(payload, default=str), QAScore, temperature=0.0)


def run(assignment_id: int, file_descriptors: list[dict[str, Any]]) -> dict[str, Any]:
    """Run QA on the delivered files. Returns the decision dict + persists.

    decision ∈ {"auto_pass", "human_review", "auto_reject"}.
    """
    row = fetch_one(
        """
        SELECT a.id, a.order_id, b.generated_brief_text
          FROM bot17_assignments a
     LEFT JOIN bot17_briefs b ON b.order_id = a.order_id
         WHERE a.id = %s
        """,
        (assignment_id,),
    )
    if not row:
        raise ValueError(f"assignment {assignment_id} not found")

    payload = {"brief": row["generated_brief_text"], "files": file_descriptors}
    try:
        result = asyncio.run(_score_async(payload))
        confidence = result.confidence
        notes = result.notes
        revision_notes = result.revision_notes
    except Exception as exc:  # noqa: BLE001
        confidence = 0
        notes = f"qa_error: {exc}"
        revision_notes = "QA model failed — manual review required."

    auto_pass = confidence >= config.qa_auto_pass_threshold()
    needs_human = (not auto_pass) and confidence >= config.qa_human_review_threshold()

    execute(
        """
        INSERT INTO bot17_qa_results (assignment_id, groq_confidence, groq_notes, auto_passed, revision_notes)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (assignment_id) DO UPDATE
          SET groq_confidence = EXCLUDED.groq_confidence,
              groq_notes = EXCLUDED.groq_notes,
              auto_passed = EXCLUDED.auto_passed,
              revision_notes = EXCLUDED.revision_notes
        """,
        (assignment_id, confidence, notes, auto_pass, revision_notes),
    )

    if auto_pass:
        execute("UPDATE bot17_orders SET status='delivered' WHERE id=%s", (row["order_id"],))
        decision = "auto_pass"
    elif needs_human:
        execute("UPDATE bot17_orders SET status='in_qa' WHERE id=%s", (row["order_id"],))
        decision = "human_review"
    else:
        execute("UPDATE bot17_assignments SET status='rejected' WHERE id=%s", (assignment_id,))
        decision = "auto_reject"
    return {"decision": decision, "confidence": confidence, "notes": notes, "revision_notes": revision_notes}
