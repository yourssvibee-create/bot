"""Deliver a cold-email order. Takes a buyer brief, returns a 3-email
sequence as Markdown. Never hits the wire itself; it only drafts."""
from __future__ import annotations

from src.llm import draft

SYSTEM = (
    "You are a senior B2B cold-email copywriter. Write a 3-email sequence. "
    "Each email: subject line + 90-140 word body + clear single CTA. "
    "No emojis. No AI tells ('As an AI...'). Output as Markdown with "
    "'### Email N — <subject>' headers."
)


def deliver(brief: str, *, target_role: str, pain_point: str, offer: str) -> str:
    prompt = (
        f"Target: {target_role}\n"
        f"Pain: {pain_point}\n"
        f"Offer: {offer}\n\n"
        f"Brief from buyer:\n{brief}\n\n"
        "Write the 3-email sequence now."
    )
    return draft(prompt, system=SYSTEM, prefer="groq").text
