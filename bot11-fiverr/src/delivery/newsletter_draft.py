"""Deliver a newsletter-issue order: one 700-1200 word issue with a
subject line, intro hook, 3 sections, and a 1-line CTA."""
from __future__ import annotations

from src.llm import draft

SYSTEM = (
    "You are a senior newsletter editor. Write one newsletter issue of "
    "700-1200 words. Output: subject line (max 55 chars), 1-line preview text, "
    "an opening hook, three ## sections with clear takeaways, a short close + CTA. "
    "No emojis. Match the voice described in the brief."
)


def deliver(brief: str, *, topic: str, audience: str, voice_sample: str = "") -> str:
    prompt = (
        f"Topic: {topic}\n"
        f"Audience: {audience}\n"
        f"Voice sample from buyer:\n{voice_sample or '(none)'}\n\n"
        f"Brief:\n{brief}\n\n"
        "Write the issue in Markdown."
    )
    return draft(prompt, system=SYSTEM, prefer="groq").text
