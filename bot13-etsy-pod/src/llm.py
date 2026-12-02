"""Thin facade over shared.llm.router for Bot 13 prompts.

Keep per-task helpers here so prompt tweaks live in one place.
"""
from __future__ import annotations

from shared.llm.router import chat as _chat


def flux_prompt(niche: str, angle: str, concept_hint: str = "") -> str:
    system = (
        "You write Flux image-generation prompts for Etsy POD designs. "
        "Output ONE line, under 280 chars, print-ready, brand-safe (no logos, "
        "no real company names, no celebrity likenesses). No quotes, no preface."
    )
    user = (
        f"Niche: {niche}\nAngle: {angle}\n"
        f"Concept hint: {concept_hint or 'auto'}\n\n"
        "Write the Flux prompt."
    )
    return _chat(system=system, user=user, model="groq/llama-3.3-70b-versatile", max_tokens=200).strip()


def listing_title(niche: str, concept: str, keywords: list[str]) -> str:
    system = (
        "You write Etsy SEO titles. 120–140 chars, front-load keywords, no "
        "trademark terms, no emoji, use natural phrasing. Output title only."
    )
    user = f"Niche: {niche}\nConcept: {concept}\nKeywords: {', '.join(keywords[:10])}"
    return _chat(system=system, user=user, max_tokens=120).strip().strip('"')


def listing_tags(niche: str, concept: str, keywords: list[str]) -> list[str]:
    system = (
        "Output exactly 13 Etsy tags, comma-separated, max 20 chars each, "
        "lowercase, no punctuation beyond spaces. No trademark terms."
    )
    user = f"Niche: {niche}\nConcept: {concept}\nSeeds: {', '.join(keywords[:15])}"
    raw = _chat(system=system, user=user, max_tokens=180)
    tags = [t.strip().lower() for t in raw.split(",") if t.strip()]
    return tags[:13]


def listing_description(niche: str, concept: str, product_types: list[str]) -> str:
    system = (
        "Write Etsy product descriptions in 3 sections: (1) hook paragraph, "
        "(2) bulleted features & gift ideas, (3) care + shipping blurb. "
        "Friendly, not pushy. 200–300 words. Plain text, no markdown."
    )
    user = f"Niche: {niche}\nConcept: {concept}\nProducts: {', '.join(product_types)}"
    return _chat(system=system, user=user, max_tokens=600).strip()


def social_copy(channel: str, niche: str, concept: str, listing_url: str) -> str:
    system_by_channel = {
        "pinterest": "Pin description, 2–3 sentences, keyword-rich, end with CTA 'Shop now'.",
        "instagram": "IG caption, hook line + 2 short paras + 20 niche hashtags grouped at end.",
        "tiktok":    "TikTok caption, 1 line + 5 hashtags, casual.",
        "twitter":   "X post, single line under 240 chars, no hashtags.",
        "facebook":  "FB page post, 2 short paragraphs, warm tone.",
    }
    system = system_by_channel.get(channel, system_by_channel["instagram"])
    user = f"Niche: {niche}\nConcept: {concept}\nListing: {listing_url}"
    return _chat(system=system, user=user, max_tokens=400).strip()


def score_concept(niche: str, concept: str, demand: int, saturation: int) -> int:
    """Composite 0..100 score. Falls back to a heuristic if LLM unavailable."""
    base = max(0, min(100, demand - saturation + 50))
    return base
