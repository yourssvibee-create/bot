"""Bot 18 anti-pillar guard.

Hard rejects any pitch/post/listing that:
  * mentions "Ominvo" (modder identity must stay separate)
  * claims Rockstar endorsement
  * invents streamer quotes
  * uses mass-pitch flattery ("love your content" etc.)

Also provides `can_upload_map` which gates on the drivable-mask flag.
"""
from __future__ import annotations

import re

from shared.logging import get_logger

log = get_logger("bot14.validators.anti_pillar")

_BANNED_PHRASES = (
    "ominvo",
    "rockstar-endorsed",
    "endorsed by rockstar",
    "love your content",
    "big fan of your channel",
    "huge fan",
)
_FAKE_QUOTE_RE = re.compile(r'"\s*[A-Z][^"]{10,120}"\s*[—-]\s*[A-Z][a-z]+')  # "quote" — Streamer


def pitch_ok(body: str) -> bool:
    low = body.lower()
    for bad in _BANNED_PHRASES:
        if bad in low:
            log.info("reject_banned", extra={"phrase": bad})
            return False
    if _FAKE_QUOTE_RE.search(body):
        log.info("reject_fake_quote")
        return False
    return True


def listing_ok(title: str, description: str) -> bool:
    return pitch_ok(title) and pitch_ok(description)


def can_upload_map(map_row: dict, *, drivable_mask_ready: bool) -> bool:
    """Hard gate: no upload until drivable_mask is baked."""
    if not drivable_mask_ready:
        log.info("reject_no_mask", extra={"map_id": str(map_row.get("id"))})
        return False
    return True


def reddit_post_ok(title: str, has_preview_card: bool) -> bool:
    if not has_preview_card:
        log.info("reject_no_preview_card")
        return False
    return pitch_ok(title)


__all__ = ["pitch_ok", "listing_ok", "can_upload_map", "reddit_post_ok"]
