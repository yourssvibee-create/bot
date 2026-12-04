"""Personalization gate.

Hard rule: the model must name ONE specific reference from the prospect's
last 7 days of content. If it can't, we SKIP that prospect entirely —
no generic fallback is allowed. Generic email lands us in the spam folder.
"""
from __future__ import annotations

import asyncio
from typing import Any

from shared.llm.router import draft

SYSTEM = (
    "You write ONE sentence that references a SPECIFIC thing from the "
    "prospect's recent public content (title, hook, product name, numbers). "
    "If you cannot identify something specific from the input, respond with "
    "exactly the word SKIP and nothing else. Never guess, never generalize."
)


async def _draft_async(prospect: dict[str, Any]) -> str:
    import json as _json

    user = _json.dumps(prospect, default=str)
    return await draft(SYSTEM, user, temperature=0.4, max_tokens=120)


def personalize(prospect: dict[str, Any]) -> str | None:
    """Return the personalized sentence, or None if the model said SKIP."""
    try:
        text = asyncio.run(_draft_async(prospect)).strip()
    except Exception:  # noqa: BLE001
        return None
    if text.upper().startswith("SKIP") or len(text) < 20:
        return None
    return text
