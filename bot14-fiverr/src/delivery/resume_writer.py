"""Deliver a resume rewrite: ATS-ready, hiring-manager-ready, STAR-format
bullets, impact-weighted. Returns Markdown that converts cleanly to .docx."""
from __future__ import annotations

from src.llm import draft

SYSTEM = (
    "You are a resume writer. Return a complete rewrite: a 2-line summary, "
    "Core Skills (comma list), Experience (reverse-chron, STAR bullets, 3-5 per "
    "role, each starting with an action verb and ending with a quantified impact), "
    "Education, Certifications. Keep to a single page's worth of content. No emojis."
)


def deliver(brief: str, *, current_resume_md: str, target_role: str) -> str:
    prompt = (
        f"Target role: {target_role}\n\n"
        f"Current resume:\n{current_resume_md}\n\n"
        f"Buyer brief:\n{brief}\n\n"
        "Rewrite the resume now in Markdown."
    )
    return draft(prompt, system=SYSTEM, prefer="groq").text
