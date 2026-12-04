"""Generate a standardized freelancer brief from the onboarding response.

Output is the text block pasted into the Upwork message to the assigned
freelancer. It MUST include: deliverable count, turnaround deadline,
brand do's/don'ts, hard constraints (file format, length), revision policy.
"""
from __future__ import annotations

import asyncio
from typing import Any

from shared.db import execute, fetch_one
from shared.llm.router import draft

SYSTEM = (
    "You write a short, concrete production brief for a freelance video "
    "editor or AI UGC creator. Format:\n\n"
    "DELIVERABLES:\n  <bulleted list, counts + specs>\n\n"
    "BRAND:\n  <3-5 do/don'ts>\n\n"
    "HARD CONSTRAINTS:\n  <resolution, duration, format, captions, file name pattern>\n\n"
    "DEADLINE: <date>\n"
    "REVISIONS: 1 free, 2nd+ at $50 or client-covered\n"
    "DELIVER TO: <Google Drive folder url>\n\n"
    "Keep each section to 60 words or fewer."
)


async def _draft_async(context: dict[str, Any]) -> str:
    import json as _json

    return await draft(SYSTEM, _json.dumps(context, default=str), temperature=0.3, max_tokens=512)


def generate(order_id: int) -> str:
    row = fetch_one(
        """
        SELECT o.id, o.service, o.tier,
               b.brand_context, b.raw_assets_drive_link, b.style_refs
          FROM bot17_orders o
     LEFT JOIN bot17_briefs b ON b.order_id = o.id
         WHERE o.id = %s
        """,
        (order_id,),
    )
    if not row:
        raise ValueError(f"order {order_id} not found")
    try:
        text = asyncio.run(_draft_async(dict(row)))
    except Exception as exc:  # noqa: BLE001
        text = f"[brief_generation_failed: {exc}]\n\nRaw order: {row}"
    execute(
        "UPDATE bot17_briefs SET generated_brief_text=%s, generated_at=NOW() WHERE order_id=%s",
        (text, order_id),
    )
    return text
