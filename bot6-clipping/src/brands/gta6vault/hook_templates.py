"""GTA6Vault — 80% GTA 6 / 20% hot gaming hook generator.

Voice: gamer-to-gamer. Hype but not cringe. No corporate tone, no
"let's check out this epic moment". Front-load game + streamer name.

Source pool: Kai Cenat, xQc, Clix, Ludwig, Jynxzi, NoPixel RP, AMP, Speed.
"""
from __future__ import annotations

import asyncio

from .. import HOOK_VARIANTS, HookSpec
from .._llm import generate_triplet

_SYSTEM = """You write 3 hook variants for a gaming clip (GTA 6 primary,
other hot titles secondary).

VOICE: gamer-to-gamer. Natural hype, never cringe. Never write
"let's check out", "you won't believe", "epic moment". Front-load the
game + streamer: "Kai's First GTA 6 Shootout" beats "GTA 6 clip".

VARIANT RULES:
- SHOCK: payoff tease. "Kai Cenat's first GTA 6 reaction →"
- MYSTERY: hide-reveal of the bug/clip/moment. "This GTA 6 bug shouldn't
  exist" — the frame will be blurred by the renderer.
- PAYOFF: cold open on the viral frame (headshot, explosion, reaction
  face). Overlay is minimal — the frame does the work.

HARD RULES:
- No slurs, no profanity in overlay/title.
- Title ≤60 chars, game name + streamer name front-loaded.
- Description: 1-2 lines, credit the streamer. Publisher appends their
  Twitch/YT link and hashtags — don't include either.
- No exclamation marks in title.
- No "FREE" or "GIVEAWAY" bait.
"""


def _fallback(speaker: str, moment: str) -> list[HookSpec]:
    sp = speaker.strip() or "Streamer"
    return [
        HookSpec(
            variant="A",
            overlay_text=f"{sp.upper()}'S FIRST GTA 6 REACTION →",
            overlay_style="shock",
            title=f"{sp}'s First GTA 6 Reaction"[:60],
            description=f"{sp} reacts to {moment}. Credit: {sp}.",
        ),
        HookSpec(
            variant="B",
            overlay_text="THIS GTA 6 MOMENT SHOULDN'T EXIST",
            overlay_style="mystery",
            title=f"This GTA 6 moment shouldn't exist — {sp}"[:60],
            description=f"{sp} caught something wild.",
            blur_first_moment=True,
        ),
        HookSpec(
            variant="C",
            overlay_text="",
            overlay_style="payoff",
            title=f"{sp} — GTA 6"[:60],
            description=f"{sp} on {moment}.",
            lead_with_viral_frame=True,
        ),
    ]


class _Voice:
    brand = "gta6vault"

    def hook_variants(
        self,
        *,
        speaker: str,
        moment_summary: str,
        transcript_excerpt: str,
    ) -> list[HookSpec]:
        triplet = asyncio.run(generate_triplet(
            system_prompt=_SYSTEM,
            speaker=speaker,
            moment_summary=moment_summary,
            transcript_excerpt=transcript_excerpt,
        ))
        if triplet is None:
            return _fallback(speaker, moment_summary)
        specs = [
            HookSpec(
                variant="A",
                overlay_text=triplet.shock.overlay_text,
                overlay_style="shock",
                title=triplet.shock.title[:60],
                description=triplet.shock.description,
            ),
            HookSpec(
                variant="B",
                overlay_text=triplet.mystery.overlay_text,
                overlay_style="mystery",
                title=triplet.mystery.title[:60],
                description=triplet.mystery.description,
                blur_first_moment=True,
            ),
            HookSpec(
                variant="C",
                overlay_text=triplet.payoff.overlay_text,
                overlay_style="payoff",
                title=triplet.payoff.title[:60],
                description=triplet.payoff.description,
                lead_with_viral_frame=True,
            ),
        ]
        assert [s.variant for s in specs] == list(HOOK_VARIANTS)
        return specs


VOICE: _Voice = _Voice()
