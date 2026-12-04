"""5-axis prospect scorer via shared.llm (Groq/Gemini/NVIDIA/OpenRouter chain).

Axes (0-20 each, total 0-100):
  fit         — does our offer solve a visible pain
  recency     — are they posting / spending recently
  pain_sig    — do they show quality gaps we can fix
  budget_sig  — is there any sign they can pay us
  decider     — can we reach the decision-maker
"""
from __future__ import annotations

import asyncio
import json
from typing import Any

from pydantic import BaseModel, Field

from shared.llm.router import score_json


class ScoreResult(BaseModel):
    fit: int = Field(ge=0, le=20)
    recency: int = Field(ge=0, le=20)
    pain_sig: int = Field(ge=0, le=20)
    budget_sig: int = Field(ge=0, le=20)
    decider: int = Field(ge=0, le=20)
    notes: str = ""


SYSTEM = (
    "You score prospects for a drop-servicing agency that sells video editing "
    "($1,497/mo retainer) and AI UGC ($997/mo retainer). Return ONLY a JSON "
    "object with keys fit, recency, pain_sig, budget_sig, decider (each 0-20) "
    "and notes (one short sentence)."
)


async def _score_async(prospect: dict[str, Any]) -> ScoreResult:
    user = json.dumps(prospect, default=str)
    return await score_json(SYSTEM, user, ScoreResult, temperature=0.1, max_tokens=256)


def score(prospect: dict[str, Any]) -> dict[str, Any]:
    """Return the full score dict + total. Falls back to zeros on model error."""
    try:
        result = asyncio.run(_score_async(prospect))
        data = result.model_dump()
    except Exception as exc:  # noqa: BLE001
        data = {
            "fit": 0,
            "recency": 0,
            "pain_sig": 0,
            "budget_sig": 0,
            "decider": 0,
            "notes": f"scorer_error: {exc}",
        }
    data["total"] = sum(int(data.get(k, 0)) for k in ("fit", "recency", "pain_sig", "budget_sig", "decider"))
    return data
