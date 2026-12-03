"""Three-angle scripter — demo, problem_solution, stat_shock.

Each script enforces the Bot 5 virality rules:
  - hook in first 3 seconds (stated question or sharp claim)
  - pattern interrupt every 8-12 seconds
  - 30-45 seconds total runtime (~90-130 words at normal TTS pace)
  - CTA to link in bio / description at the end
"""
from __future__ import annotations

from typing import Any

from shared.logging import get_logger

from src.llm import LLMError, draft

log = get_logger("bot16.generate.scripter")


_ANGLE_PROMPTS = {
    "demo": (
        "Angle: DEMO. Show the product doing the thing. "
        "Hook with a surprising capability. Body = three short action beats."
    ),
    "problem_solution": (
        "Angle: PROBLEM-SOLUTION. Open with a frustrating everyday problem the viewer recognizes. "
        "Introduce the product as the fix. End with the obvious next step."
    ),
    "stat_shock": (
        "Angle: STAT-SHOCK. Open with a specific number or statistic that reframes the product. "
        "One sharp fact, one counter-intuitive claim, one visual payoff."
    ),
}


def three_angles(product: dict[str, Any]) -> dict[str, str]:
    out: dict[str, str] = {}
    for angle, angle_instructions in _ANGLE_PROMPTS.items():
        try:
            out[angle] = _one(angle_instructions, product)
        except LLMError as e:
            log.warning("script %s/%s failed: %s", product.get("id"), angle, e)
            out[angle] = _fallback(angle, product)
    return out


def _one(angle_instructions: str, product: dict[str, Any]) -> str:
    prompt = (
        "Write a 30-45 second TikTok Shop affiliate video script.\n\n"
        f"{angle_instructions}\n\n"
        "HARD RULES:\n"
        "- Hook in first 3 seconds (first sentence must grab).\n"
        "- Pattern interrupt every 8-12 seconds (scene change / new claim / counter-point).\n"
        "- 90-130 words total. Short sentences. No filler.\n"
        "- End with: 'Tap the link to grab it.'\n"
        "- Plain text, no scene labels, no [brackets], no emojis.\n\n"
        f"PRODUCT:\n"
        f"- title: {product.get('title')}\n"
        f"- price: ${product.get('price')}\n"
        f"- commission: {product.get('commission_pct')}\n\n"
        "Write the script now, as the voice-over will say it."
    )
    d = draft(prompt, prefer="groq")
    return d.text.strip()


def _fallback(angle: str, product: dict[str, Any]) -> str:
    title = product.get("title") or "this product"
    if angle == "demo":
        return (
            f"You need to see this. {title} is doing something I didn't expect. "
            "Three things in ten seconds. One: it just works out of the box. Two: it fits in your hand. "
            "Three: everyone who sees it asks where I got it. Tap the link to grab it."
        )
    if angle == "problem_solution":
        return (
            "Problem: you've been doing this the hard way for years. "
            f"{title} fixes it in ten seconds. You plug it in. It just works. "
            "I didn't believe it either — then I tried it. Tap the link to grab it."
        )
    return (
        f"Ninety percent of people don't know this. {title} costs less than a coffee a day and "
        "replaces something you're overpaying for. One number: look at the reviews. "
        "Another number: look at how fast it ships. Tap the link to grab it."
    )
