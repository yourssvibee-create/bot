"""Turn a GateDecision into a finished Fiverr gig spec: title, description,
three tiers, tags. Uses the LLM router with Groq first.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from typing import Any, Optional

from src.assurance.gate import GateDecision
from src.llm import draft


@dataclass
class GigSpec:
    title: str
    description_md: str
    tags: list[str]
    packages: dict[str, Any]
    provider_used: str


_SYSTEM = (
    "You are an expert Fiverr gig copywriter. Output JSON only, no prose. "
    "Fields: title (<=80 char, starts 'I will'), description_md (300-800 words, "
    "benefit-led, scannable, 3-5 bullet FAQs at the end), tags (array of 5 single "
    "words, lowercase, no #), packages ({basic:{title,desc,delivery_days,revisions},"
    "standard:{...},premium:{...}})."
)


def _prompt(d: GateDecision) -> str:
    winning = (d.bundle.winning_titles if d.bundle else [])[:5]
    pkg = d.suggested_packages or {}
    return (
        f"Category: {d.category}\n"
        f"Target buyer price corridor: basic ${pkg.get('basic', {}).get('price', '?')}, "
        f"standard ${pkg.get('standard', {}).get('price', '?')}, "
        f"premium ${pkg.get('premium', {}).get('price', '?')}.\n"
        f"Winning competitor titles:\n- " + "\n- ".join(winning) + "\n\n"
        "Write an on-brand, believable solo-seller gig that would rank for this category. "
        "Avoid overclaiming certifications. Package names must be 1-2 words."
    )


def generate(decision: GateDecision) -> GigSpec:
    d = draft(_prompt(decision), system=_SYSTEM, prefer="groq")
    data = _parse(d.text)
    return GigSpec(
        title=(data.get("title") or decision.suggested_title or f"I will deliver {decision.category}")[:80],
        description_md=data.get("description_md") or "",
        tags=[str(t).lower().lstrip("#")[:20] for t in (data.get("tags") or [])][:5],
        packages=data.get("packages") or (decision.suggested_packages or {}),
        provider_used=d.provider,
    )


def _parse(text: str) -> dict[str, Any]:
    """Robust JSON extract — the model sometimes wraps in ```json fences."""
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        # Best-effort salvage: drop trailing commas.
        cleaned = re.sub(r",\s*([\}\]])", r"\1", m.group(0))
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return {}
