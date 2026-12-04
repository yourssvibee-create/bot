"""VoicePack dataclass + the three gate checks every draft must pass."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Callable


# ─── Banned claims ───────────────────────────────────────────────────────
# Ominvo does NOT currently support review flows on these platforms. Any
# draft that claims it does gets rejected before it leaves the drafter.

BANNED_CLAIMS: tuple[str, ...] = (
    # Phrases that assert support for a platform we only have "coming soon".
    "ominvo supports meta",
    "ominvo supports facebook reviews",
    "ominvo supports instagram reviews",
    "ominvo supports trustpilot",
    "ominvo supports yelp",
    "we integrate with meta",
    "we integrate with trustpilot",
    "we integrate with yelp",
    "works with meta reviews",
    "works with trustpilot",
    "works with yelp",
    "we pull yelp reviews",
    "we pull trustpilot reviews",
    "we pull meta reviews",
)


# Non-Ominvo tools we can honestly recommend. The credibility rule for
# Quora answers requires at least one of these alongside Ominvo.

NON_OMINVO_ALTERNATIVES: tuple[str, ...] = (
    "Birdeye",
    "Podium",
    "Grade.us",
    "ReviewTrackers",
    "NiceJob",
    "Swell",
    "Trustmary",
)


class VoiceCheckError(ValueError):
    """Raised when a draft violates the voice-pack contract."""


@dataclass(frozen=True)
class VoicePack:
    channel: str                              # "reddit" | "quora" | "x"
    first_reply_prompt: str                   # LLM system/user prompt for public reply
    dm_prompt: str                            # LLM prompt for follow-up DM
    requires_credibility_tool: bool = False   # Quora: must name a non-Ominvo tool
    allow_link_in_public: bool = False        # Quora allows signature link; others don't
    word_count: tuple[int, int] = (40, 120)   # (min, max) for the public reply
    extras: dict = field(default_factory=dict)


_REGISTRY: dict[str, VoicePack] = {}


def register(pack: VoicePack) -> VoicePack:
    _REGISTRY[pack.channel] = pack
    return pack


def pack_for(channel: str) -> VoicePack:
    try:
        return _REGISTRY[channel]
    except KeyError as e:
        raise VoiceCheckError(f"no voice pack registered for channel: {channel}") from e


# ─── Gate checks ─────────────────────────────────────────────────────────

_URL_RE = re.compile(r"https?://\S+", re.IGNORECASE)
_OMINVO_RE = re.compile(r"\bominvo\b", re.IGNORECASE)


def check_banned_claims(text: str) -> None:
    """Raise if the draft claims support for Meta / Trustpilot / Yelp."""
    low = " ".join(text.lower().split())
    for claim in BANNED_CLAIMS:
        if claim in low:
            raise VoiceCheckError(f"banned claim detected: {claim!r}")


def check_no_link(text: str, *, allow_ominvo_mention: bool = False) -> None:
    """First public replies on Reddit/X must have no URL and no Ominvo mention."""
    if _URL_RE.search(text):
        raise VoiceCheckError("public reply must not contain a URL")
    if not allow_ominvo_mention and _OMINVO_RE.search(text):
        raise VoiceCheckError("public reply must not name Ominvo (save it for the DM)")


def check_credibility(text: str) -> None:
    """Quora answers must name at least one non-Ominvo alternative."""
    low = text.lower()
    if not any(tool.lower() in low for tool in NON_OMINVO_ALTERNATIVES):
        raise VoiceCheckError(
            "Quora answer must name at least one non-Ominvo tool "
            f"(one of: {', '.join(NON_OMINVO_ALTERNATIVES)})"
        )


def validate_public(text: str, pack: VoicePack) -> None:
    check_banned_claims(text)
    if pack.allow_link_in_public:
        # Quora: link in signature allowed; Ominvo mention allowed; credibility required.
        if pack.requires_credibility_tool:
            check_credibility(text)
    else:
        check_no_link(text, allow_ominvo_mention=False)
    wc = len(text.split())
    lo, hi = pack.word_count
    if not (lo <= wc <= hi):
        raise VoiceCheckError(f"word count {wc} outside {lo}..{hi} for {pack.channel}")


def validate_dm(text: str) -> None:
    check_banned_claims(text)
    # DMs may mention Ominvo and may carry a link, but must still include an
    # exit ramp — phrased as "no worries", "either way", "no stress", or
    # "happy to answer questions either way".
    exit_markers = ("no worries", "either way", "no stress", "no pressure",
                    "happy to answer", "if not")
    low = text.lower()
    if not any(m in low for m in exit_markers):
        raise VoiceCheckError("DM must include an exit-ramp phrase")


__all__ = [
    "BANNED_CLAIMS",
    "NON_OMINVO_ALTERNATIVES",
    "VoiceCheckError",
    "VoicePack",
    "check_banned_claims",
    "check_credibility",
    "check_no_link",
    "pack_for",
    "register",
    "validate_public",
    "validate_dm",
]
