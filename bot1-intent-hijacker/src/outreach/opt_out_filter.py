"""Bot 1's entry into the shared opt-out blocklist.

Thin wrapper over `shared.outreach_optout` so the nightly dispatcher
reads one import and bot1-specific logging stays in bot1's namespace.

Blocklist is shared across Bot 1 (intent hijacker), Bot 8 (affiliate),
and Bot 21 (when built) — one "stop" kills contact on all three.
Bot 9 has no per-recipient outbound (newsletter-publish only) and is
intentionally out of scope. Bot 2 is also out (replies, not cold
outreach).

Bot 1 reaches prospects on three channels:
  - contact_form: handle = site hostname
  - reddit / quora / x: handle = username parsed from the reply url
"""
from __future__ import annotations

from typing import Optional
from urllib.parse import urlparse

from shared.logging import get_logger
from shared.outreach_optout import (
    is_opted_out as _is_opted_out,
    matches_stop_phrase as _matches_stop_phrase,
    record as _record,
)

log = get_logger("bot1.outreach.opt_out_filter")

_ORIGIN = "bot1"


def _hostname(url: str) -> str:
    try:
        return (urlparse(url).hostname or "").lower().lstrip("www.")
    except Exception:
        return ""


def _social_handle(channel: str, url: str) -> str:
    """Pull the target username out of a social reply url.

    reddit:  https://reddit.com/r/<sub>/comments/<id>/<slug>/<comment>  -> sub (we can't
             always see the OP without an API call; the subreddit is the stable
             contact we can block on)
    quora:   https://quora.com/profile/Jane-Doe/...  -> Jane-Doe
    x:       https://x.com/<handle>/status/<id>      -> handle
    """
    try:
        p = urlparse(url)
        parts = [s for s in p.path.split("/") if s]
    except Exception:
        return ""
    if not parts:
        return ""
    if channel == "reddit":
        # /r/<sub>/...
        if parts[0].lower() == "r" and len(parts) >= 2:
            return parts[1]
        return ""
    if channel == "quora":
        if parts[0].lower() == "profile" and len(parts) >= 2:
            return parts[1]
        return ""
    if channel == "x":
        return parts[0]
    return ""


async def is_blocked_contact_form(website_url: str) -> bool:
    host = _hostname(website_url)
    if not host:
        return False
    return await _is_opted_out(platform="contact_form", handle=host)


async def is_blocked_social(channel: str, url: str) -> bool:
    handle = _social_handle(channel, url)
    if not handle:
        return False
    return await _is_opted_out(platform=channel, handle=handle)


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
