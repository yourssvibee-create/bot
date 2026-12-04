"""Bot 1 outreach voice pack.

One rule: sound like a shop owner who built a tool because Birdeye burned
them. Never like SaaS marketing.

Every drafted message passes three checks:
  1. Quote their specific pain in the first sentence (not generic).
  2. Give one piece of value before any Ominvo mention — a tactical tip,
     a free diagnosis, or a non-Ominvo recommendation.
  3. Interest-based soft CTA with an exit ramp ("if useful, happy to
     share — otherwise [alternative] works").

Two-step flow across Reddit / Quora / X:
  - Public reply: pure help, zero link, zero Ominvo mention (Quora is
    the exception — long-form answer with Ominvo named *alongside*
    non-Ominvo alternatives).
  - DM / follow-up: only after they engage with the public reply.
"""
from __future__ import annotations

from .pack import (
    BANNED_CLAIMS,
    NON_OMINVO_ALTERNATIVES,
    VoiceCheckError,
    VoicePack,
    check_banned_claims,
    check_credibility,
    check_no_link,
    pack_for,
)
from . import quora, reddit, x  # noqa: F401 — register packs

__all__ = [
    "BANNED_CLAIMS",
    "NON_OMINVO_ALTERNATIVES",
    "VoiceCheckError",
    "VoicePack",
    "check_banned_claims",
    "check_credibility",
    "check_no_link",
    "pack_for",
]
