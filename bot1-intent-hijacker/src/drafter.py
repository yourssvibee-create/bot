"""Reply drafter — shop-owner voice, two-step (public → DM after engagement).

Returns a DraftPair: `public` is the first touch (Reddit comment, X public
reply, Quora answer). `dm` is held until the prospect engages with the
public reply. Both sides run through the voice-pack gate checks before the
drafter returns, so garbage never reaches the dispatcher.

SKIP semantics are preserved: if the LLM returns "SKIP" for the public
reply, the whole pair is None and the orchestrator drops the signal.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from shared.llm import draft as llm_draft
from shared.logging import get_logger

from .voice import VoiceCheckError, pack_for
from .voice.pack import validate_dm, validate_public

log = get_logger("bot1.drafter")


@dataclass
class DraftPair:
    channel: str
    public: str            # the public reply / Quora answer / X public post
    dm: Optional[str]      # follow-up DM; None means "generate on engagement"


async def draft_public(signal: dict, channel: str) -> Optional[str]:
    """Draft the FIRST public reply. No link, no Ominvo mention (Quora
    excepted). Returns None if the model voted SKIP or voice checks failed.
    """
    pack = pack_for(channel)
    prompt = pack.first_reply_prompt.format(
        subreddit=signal.get("subreddit") or "",
        title=(signal.get("title") or "").strip() or "(no title)",
        body=(signal.get("body") or "").strip() or "(no body)",
        pain_point=(signal.get("pain_point") or signal.get("reason") or "").strip()
                   or "(unspecified)",
        vertical=signal.get("vertical") or "small business",
    )
    text = await llm_draft(
        prompt,
        "Write the reply now. Follow every rule above.",
        temperature=0.6,
        max_tokens=1600,
    )
    stripped = text.strip()
    if _is_skip(stripped):
        log.info("draft_skipped_public", extra={"url": signal.get("url"), "channel": channel})
        return None
    try:
        validate_public(stripped, pack)
    except VoiceCheckError as e:
        log.warning("voice_check_failed_public",
                    extra={"url": signal.get("url"), "channel": channel, "err": str(e)})
        return None
    return stripped


async def draft_dm(signal: dict, channel: str, their_reply: str) -> Optional[str]:
    """Draft the follow-up DM AFTER the prospect engaged with the public
    reply. Called by the engagement watcher, not by the main dispatch loop.
    """
    pack = pack_for(channel)
    prompt = pack.dm_prompt.format(
        their_reply=(their_reply or "").strip() or "(no reply text captured)",
        pain_point=(signal.get("pain_point") or signal.get("reason") or "").strip()
                   or "(unspecified)",
    )
    text = await llm_draft(
        prompt,
        "Write the DM now.",
        temperature=0.55,
        max_tokens=600,
    )
    stripped = text.strip()
    if _is_skip(stripped):
        return None
    try:
        validate_dm(stripped)
    except VoiceCheckError as e:
        log.warning("voice_check_failed_dm",
                    extra={"url": signal.get("url"), "channel": channel, "err": str(e)})
        return None
    return stripped


# ─── Back-compat shim ────────────────────────────────────────────────────
# The orchestrator still calls `draft_reply(signal, channel)` expecting a
# single string. Keep it as a thin wrapper over `draft_public` so existing
# callers compile without changes while we migrate them to two-step.

async def draft_reply(signal: dict, channel: str) -> Optional[str]:
    return await draft_public(signal, channel)


def _is_skip(text: str) -> bool:
    t = text.strip().upper()
    return t == "SKIP" or t.startswith("SKIP\n") or t.startswith("SKIP ")


__all__ = ["DraftPair", "draft_public", "draft_dm", "draft_reply"]
