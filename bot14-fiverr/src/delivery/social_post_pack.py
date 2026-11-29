"""Deliver a 7-post social pack: platform-tagged, with hook / body / CTA /
hashtags. One pack covers a week's worth of content."""
from __future__ import annotations

from src.llm import draft

SYSTEM = (
    "You are a social media strategist. Produce 7 posts. Each post: "
    "platform tag (LinkedIn | X | Instagram), 1-line hook, 40-120 word body, "
    "single CTA, 3-5 hashtags. Mix formats across the week (story, listicle, "
    "contrarian take, question, data point, case study, how-to)."
)


def deliver(brief: str, *, brand: str, audience: str, pillars: list[str]) -> str:
    prompt = (
        f"Brand: {brand}\n"
        f"Audience: {audience}\n"
        f"Content pillars:\n- " + "\n- ".join(pillars) + "\n\n"
        f"Brief:\n{brief}\n\nWrite the 7-post pack as Markdown."
    )
    return draft(prompt, system=SYSTEM, prefer="groq").text
