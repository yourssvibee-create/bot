"""ViralClips — podcasts/interviews hook generator.

Voice: respectful of the source, lets the clip speak. Don't editorialize —
the moment is the content. Speaker name front-loaded.

Source pool: Theo Von, Shawn Ryan, Chris Williamson (Modern Wisdom),
Steven Bartlett (DOAC), Joe Rogan, Lex Fridman, Dave Portnoy, PBD Podcast,
Flagrant 2, Hamish & Andy (AU), MAFS AU.
"""
from __future__ import annotations

import asyncio

from .. import HOOK_VARIANTS, HookSpec
from .._llm import generate_triplet

_SYSTEM = """You write 3 hook variants for a podcast/interview clip.

VOICE: respectful of the speaker. Never editorialize. The clip speaks for
itself. Reader should feel curious, not clickbaited. Front-load the
speaker's name when it carries weight (Theo Von, Chris Williamson, Steven
Bartlett, Joe Rogan, Hamish & Andy, etc).

VARIANT RULES:
- SHOCK: a declarative statement that implies the answer is wild.
  Example: "Theo's answer here is insane"  — direct, not sensationalist.
- MYSTERY: a question or hide-reveal framing. The clip will blur the
  answer frame visually. Example: "[Speaker] was asked the one question
  nobody asks"
- PAYOFF: leads with the conclusion / defining moment, context after.
  Example: "This is why Chris Williamson is different"

HARD RULES:
- No slurs, no profanity in overlay/title.
- No AI-generated speaker quotes. Only paraphrase or neutral framing.
- Title ≤60 chars, speaker name front-loaded when known.
- Description: 1-2 lines, neutral ("Full podcast link in bio" is added
  by the publisher — don't include it).
- Never use exclamation marks in title. Caps allowed only for overlay_text.
"""


def _fallback(speaker: str, moment: str) -> list[HookSpec]:
    """Deterministic hooks when LLM is unreachable. Boring but on-voice."""
    sp = speaker.strip() or "This guest"
    return [
        HookSpec(
            variant="A",
            overlay_text=f"{sp.upper()}'S ANSWER HERE IS INSANE",
            overlay_style="shock",
            title=f"{sp}'s answer here is insane"[:60],
            description=f"{sp} on {moment}. Full podcast in bio.",
        ),
        HookSpec(
            variant="B",
            overlay_text=f"{sp.upper()} WAS ASKED THE ONE QUESTION NOBODY ASKS",
            overlay_style="mystery",
            title=f"{sp} was asked the one question nobody asks"[:60],
            description=f"The answer wasn't what anyone expected.",
            blur_first_moment=True,
        ),
        HookSpec(
            variant="C",
            overlay_text=f"THIS IS WHY {sp.upper()} IS DIFFERENT",
            overlay_style="payoff",
            title=f"This is why {sp} is different"[:60],
            description=f"{sp} on {moment}.",
            lead_with_viral_frame=True,
        ),
    ]


class _Voice:
    brand = "viralclips"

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
