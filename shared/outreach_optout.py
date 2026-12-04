"""Shared opt-out blocklist across Bot 1 (intent hijacker), Bot 8
(affiliate recruiter), and Bot 9 (newsletter outreach).

Brief rule (Bot 8 voice pack, "Account separation + routing"):
    One "stop" kills contact across all three bots.

Bot 8 previously kept opt-outs in `bot8_optouts`, siloed. This module
owns a new `shared_outreach_optouts` table that all three bots append
to and read from. The old bot8_optouts table stays writeable for a
transition window; `is_opted_out` checks both.

Lookup is by (platform, handle) rather than internal prospect UUID so
a block from Bot 9 reaches a Bot 8 outreach that scraped the same
handle from a different source. Email-channel opt-outs use
platform='email' + handle=lowercased-address.

Origin bot is recorded for diagnostics only — the block itself applies
to every bot regardless of who logged it.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from shared.db import execute, fetch_one
from shared.logging import get_logger

log = get_logger("shared.outreach_optout")

# Regex-equivalent trigger phrases. Caller may run a classifier first
# (Groq / regex) and pass the matched reason in; these are a last-resort
# literal check for the dispatcher.
STOP_TRIGGERS: tuple[str, ...] = (
    "stop", "unsubscribe", "not interested", "no thanks",
    "don't contact", "do not contact", "please stop", "remove me",
    "take me off", "leave me alone",
)


@dataclass(frozen=True)
class OptOutHit:
    platform: str
    handle: str
    origin_bot: str
    reason: str


def _normalize_handle(platform: str, handle: str) -> str:
    h = (handle or "").strip().lstrip("@")
    if platform == "email":
        return h.lower()
    return h


async def record(
    *,
    platform: str,
    handle: str,
    origin_bot: str,
    reason: str = "user_stop",
    prospect_id: Optional[str] = None,
) -> None:
    """Idempotent insert. Safe to call repeatedly on the same handle."""
    h = _normalize_handle(platform, handle)
    if not h:
        log.warning("optout_record_empty_handle bot=%s platform=%s", origin_bot, platform)
        return
    await execute(
        """
        INSERT INTO shared_outreach_optouts
          (platform, handle, origin_bot, reason, prospect_ref, added_at)
        VALUES (%s, %s, %s, %s, %s, NOW())
        ON CONFLICT (platform, handle) DO NOTHING
        """,
        (platform, h, origin_bot, reason[:200], prospect_id),
    )
    log.info("optout_recorded platform=%s handle=%s bot=%s", platform, h, origin_bot)


async def is_opted_out(*, platform: str, handle: str) -> bool:
    """True if (platform, handle) is in the shared blocklist OR the
    legacy bot8_optouts (checked via prospect handle)."""
    h = _normalize_handle(platform, handle)
    if not h:
        return False
    hit = await fetch_one(
        "SELECT 1 FROM shared_outreach_optouts WHERE platform = %s AND handle = %s",
        (platform, h),
    )
    if hit:
        return True
    # Legacy path: bot8 kept its own table keyed on prospect_id. Honor
    # it by joining through bot8_prospects on handle. Cheap because of
    # the idx_bot8_prospects_handle_platform index.
    legacy = await fetch_one(
        """
        SELECT 1
          FROM bot8_optouts o
          JOIN bot8_prospects p ON p.id = o.prospect_id
         WHERE p.platform = %s AND lower(p.handle) = lower(%s)
         LIMIT 1
        """,
        (platform, h),
    )
    return bool(legacy)


def matches_stop_phrase(text: str) -> Optional[str]:
    """Literal-match the body of an inbound reply against STOP_TRIGGERS.
    Returns the trigger string or None. Callers should ALSO run a Groq
    classifier — this is only the backup."""
    if not text:
        return None
    lo = text.lower()
    for t in STOP_TRIGGERS:
        if t in lo:
            return t
    return None
