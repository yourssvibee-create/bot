"""Bot 19 anti-pillar guard.

Rejects:
  * flattery openers ("love your content", "big fan", "killing it")
  * claims of proprietary data advantage
  * gated-report hints ("sign up to see", "subscribe for details")
  * testimonial fabrications
"""
from __future__ import annotations

import re

from shared.logging import get_logger

log = get_logger("bot15.validators.anti_pillar")

_BANNED = (
    "love your content",
    "big fan",
    "huge fan",
    "killing it",
    "proprietary data",
    "exclusive data",
    "sign up to see",
    "subscribe to see",
    "subscribe for details",
    "upgrade to read",
)
_FAKE_QUOTE_RE = re.compile(r'"\s*[A-Z][^"]{10,120}"\s*[—-]\s*[A-Z][a-z]+')


def pitch_ok(body: str) -> bool:
    low = body.lower()
    for b in _BANNED:
        if b in low:
            log.info("reject_banned", extra={"phrase": b})
            return False
    if _FAKE_QUOTE_RE.search(body):
        log.info("reject_fake_quote")
        return False
    return True


def report_ok(findings: list[dict]) -> bool:
    """Reject reports that would mislead: suspiciously-sized samples."""
    for f in findings:
        if f.get("sample_size") is not None and int(f["sample_size"]) < 5:
            log.info("reject_small_sample")
            return False
    return True


def can_dispatch(*, min_followers: int, streamer: dict, is_live: bool) -> bool:
    if (streamer.get("followers") or 0) < min_followers:
        return False
    if is_live:
        return False
    return True


__all__ = ["pitch_ok", "report_ok", "can_dispatch"]
