"""Bot 8's entry into the shared opt-out blocklist.

Thin wrapper over `shared.outreach_optout` so dispatcher/approval code
reads one import instead of plumbing the shared module everywhere, and
so Bot 8-specific logging stays in Bot 8's namespace.

Blocklist is shared across Bot 1 (intent hijacker), Bot 8 (affiliate),
Bot 9 (newsletter outreach) — one "stop" kills contact on all three.
Bot 2 is intentionally NOT in the blocklist (its DMs are replies, not
cold outreach).
"""
from __future__ import annotations

from typing import Optional

from shared.logging import get_logger
from shared.outreach_optout import (
    is_opted_out as _is_opted_out,
    matches_stop_phrase as _matches_stop_phrase,
    record as _record,
)

log = get_logger("bot8.outreach.opt_out_filter")

_ORIGIN = "bot8"


async def is_blocked(*, platform: str, handle: str) -> bool:
    return await _is_opted_out(platform=platform, handle=handle)


async def record_stop(
    *,
    platform: str,
    handle: str,
    reason: str = "user_stop",
    prospect_id: Optional[str] = None,
) -> None:
    await _record(
        platform=platform,
        handle=handle,
        origin_bot=_ORIGIN,
        reason=reason,
        prospect_id=prospect_id,
    )


def inbound_reply_is_stop(text: str) -> Optional[str]:
    """Pre-classifier literal match. Returns the matched trigger phrase
    or None. Callers should ALSO run Groq to catch paraphrases."""
    return _matches_stop_phrase(text)
