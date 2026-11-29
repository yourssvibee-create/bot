"""Deliver a product-description order: 3 variants per product, each with
a headline, scannable body, and 5 SEO bullets."""
from __future__ import annotations

from src.llm import draft

SYSTEM = (
    "You are an e-commerce copywriter. For each product, return 3 variants. "
    "Each variant: a 10-word headline, a 60-100 word body, exactly 5 scannable "
    "bullets. No emojis. Benefit-forward. Output as Markdown with '## Variant N' headers."
)


def deliver(brief: str, *, product_name: str, features: list[str], tone: str = "professional") -> str:
    prompt = (
        f"Product: {product_name}\n"
        f"Tone: {tone}\n"
        f"Key features:\n- " + "\n- ".join(features) + "\n\n"
        f"Brief:\n{brief}\n\nWrite all 3 variants."
    )
    return draft(prompt, system=SYSTEM, prefer="groq").text
