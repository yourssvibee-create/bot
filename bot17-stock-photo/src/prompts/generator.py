"""Flux prompt generator.

For every (concept, angle, palette) triple, Groq writes one focused Flux
prompt plus a shared negative prompt. The prompts enforce the project-
wide commercial-safety rules (no faces / no brand logos / no copyrighted
text) at the text level — the vision pass in `safety/` is the second gate.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from shared.llm import draft
from shared.logging import get_logger

from src.config import ANGLES, angles_per_concept, palettes_per_angle

log = get_logger("bot17.prompts")


PALETTES: dict[str, str] = {
    "warm-neutral":   "warm beige, soft cream, toasted sand, muted terracotta accents",
    "cool-neutral":   "cool grey, soft slate, muted blue-white, silver accents",
    "vibrant-pop":    "saturated teal, coral, lemon, high-contrast daylight",
    "earth-tone":     "olive, ochre, umber, forest, matte natural light",
    "pastel-soft":    "pale blush, mint, lavender, buttermilk, overcast daylight",
    "monochrome-bw":  "pure monochrome, deep blacks, bright whites, strong contrast",
    "corporate-blue": "navy, steel blue, slate, office daylight, clean highlights",
}


ANGLE_INSTRUCTIONS = {
    "hero":        "tight framing, shallow depth of field, 50mm, subject centered, premium editorial lighting",
    "wide":        "wide establishing shot, 24mm, subject in environment with negative space for text overlay",
    "flatlay":     "top-down flat lay, 90° camera, clean seamless white background, soft shadow",
    "conceptual":  "metaphor-driven conceptual illustration, minimalist, iconographic, strong negative space",
}


_NEGATIVE = (
    "recognizable human faces, celebrities, politicians, named brands, brand logos, "
    "trademarks, watermark, signature, text, copyrighted characters, poster of film, "
    "deformed hands, extra fingers, lowres, blurry, jpeg artifacts, oversaturated"
)


@dataclass
class PromptSpec:
    angle: str
    palette: str
    prompt: str
    negative_prompt: str


_LLM_PROMPT = """Write ONE Flux text-to-image prompt (plain English, ≤280 chars, no lists).

Concept: {title}
Category: {category}
Camera/composition: {angle_instr}
Color palette: {palette_name} — {palette_desc}

Rules (ENFORCE):
- Subject must NOT be a recognizable person — use silhouettes, back-turned figures, hands-only, over-the-shoulder, or no people.
- NO brand logos, NO text, NO copyrighted characters.
- Aim for commercial stock feel: clean, crisp, editorial.
- 4K photographic realism unless category is 'abstract' or 'conceptual' — those may be illustrative.

Return ONLY the prompt sentence. No preamble, no quotes."""


def build_prompts(title: str, category: str, seed_keywords: Iterable[str]) -> list[PromptSpec]:
    """Produce angles × palettes prompt specs (default 4 × 3 = 12)."""
    palette_slugs = list(PALETTES.keys())[: max(1, palettes_per_angle())]
    chosen_angles = list(ANGLES)[: max(1, angles_per_concept())]

    out: list[PromptSpec] = []
    for angle in chosen_angles:
        for pslug in palette_slugs:
            pdesc = PALETTES[pslug]
            try:
                p = draft(_LLM_PROMPT.format(
                    title=title,
                    category=category,
                    angle_instr=ANGLE_INSTRUCTIONS[angle],
                    palette_name=pslug,
                    palette_desc=pdesc,
                )).strip().strip('"').strip()
            except Exception as e:
                log.warning("bot17.prompts.llm_fail", extra={"err": str(e)})
                p = _fallback(title, angle, pslug, pdesc)
            p = p[:500]
            out.append(PromptSpec(angle=angle, palette=pslug, prompt=p, negative_prompt=_NEGATIVE))
    return out


def _fallback(title: str, angle: str, palette: str, pdesc: str) -> str:
    return (
        f"{title}, {ANGLE_INSTRUCTIONS[angle]}, color palette: {pdesc}, "
        "no recognizable faces, no logos, no text, professional stock photography, 4K"
    )
