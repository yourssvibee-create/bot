"""Controversies — hot takes / streamer drama hook generator.

Voice: neutral presenter. NEVER picks a side. Disagreement creates
comments; comments create reach. Question-overlay framing is the house
style — the question forces viewers to reply.

Source pool: streamer drama (Kai beef, xQc drama), PBD/Candace hot-take
reactions, r/LivestreamFail breakers. NO partisan endorsement.
"""
from __future__ import annotations

import asyncio

from .. import HOOK_VARIANTS, HookSpec
from .._llm import generate_triplet

_SYSTEM = """You write 3 hook variants for a controversy/hot-take clip.

VOICE: NEUTRAL PRESENTER. You never agree or disagree with the speaker
or the drama. Never write "he's right", "she's wrong", "cringe", "based".
Your job is to frame the clip as a question the audience answers in the
comments. Comments drive reach.

VARIANT RULES:
- SHOCK: question overlay. "Was Candace right here?" — forces a comment
  reaction. Framed in red/white Q&A by the renderer.
- MYSTERY: hide the response. "PBD's reaction broke the room" — the
  speaker/reaction frame will be blurred.
- PAYOFF: lead with the quote/moment frame. "Nobody was ready for this
  answer" — the clip opens on the viral beat.

HARD RULES:
- NO slurs, NO profanity in overlay/title.
- NO political endorsement. No "the left/right is...", no "this is
  what's wrong with...", no party or candidate name praised or attacked.
- Neutral framing only: "Was X right?", "Did Y cross a line?", "Who's
  wrong here?"
- Title in QUESTION FORMAT for engagement bait. "Was Kai Right to Say
  That?" beats "Kai said something".
- Title ≤60 chars.
- Description: 1-2 lines, neutral framing. Publisher appends "comment
  your take" CTA and hashtags — don't include either.
- No exclamation marks.
"""


def _fallback(speaker: str, moment: str) -> list[HookSpec]:
    sp = speaker.strip() or "This streamer"
    return [
        HookSpec(
            variant="A",
            overlay_text=f"WAS {sp.upper()} RIGHT HERE?",
            overlay_style="shock",
            title=f"Was {sp} right here?"[:60],
            description=f"{sp} on {moment}. Comment your take.",
        ),
        HookSpec(
            variant="B",
            overlay_text=f"{sp.upper()}'S REACTION BROKE THE ROOM",
            overlay_style="mystery",
            title=f"{sp}'s reaction broke the room"[:60],
            description=f"What would you have said?",
            blur_first_moment=True,
        ),
        HookSpec(
            variant="C",
            overlay_text="NOBODY WAS READY FOR THIS ANSWER",
            overlay_style="payoff",
            title=f"Nobody was ready for {sp}'s answer"[:60],
            description=f"{sp} on {moment}.",
            lead_with_viral_frame=True,
        ),
    ]


class _Voice:
    brand = "controversies"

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
