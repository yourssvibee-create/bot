"""Angle→prompt generator. Each niche gets 10–20 variants/day cycled
across 4 angle types. Kept small so prompt tweaks are obvious.
"""
from __future__ import annotations

import random
from typing import Iterable

from src import llm

ANGLES = ("typography", "illustrated", "retro", "minimalist")

_ANGLE_SEEDS: dict[str, tuple[str, ...]] = {
    "typography": (
        "serif slab with gold foil accents",
        "hand-lettered script, warm cream background",
        "bold condensed sans, textured ink",
    ),
    "illustrated": (
        "flat vector illustration, 3-color palette",
        "watercolor character portrait, soft edges",
        "line-and-fill mascot, bold outline",
    ),
    "retro": (
        "70s sunset badge, muted mustard & rust",
        "vintage varsity crest, athletic tri-color",
        "80s neon chrome text with starburst",
    ),
    "minimalist": (
        "single-line continuous illustration, black on white",
        "geometric monoline icon, centered composition",
        "negative-space minimal poster layout",
    ),
}


def plan_variants(niche: str, concept_hints: Iterable[str], per_angle: int = 3) -> list[dict]:
    """Return a list of {angle, concept, flux_prompt} rows."""
    hints = list(concept_hints) or [niche]
    out: list[dict] = []
    for angle in ANGLES:
        seeds = _ANGLE_SEEDS[angle]
        for i in range(per_angle):
            concept = random.choice(hints)
            seed = seeds[i % len(seeds)]
            prompt = llm.flux_prompt(niche=niche, angle=angle, concept_hint=f"{concept}; style: {seed}")
            out.append({"angle": angle, "concept": concept, "flux_prompt": prompt})
    return out
