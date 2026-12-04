"""Bot 20 anti-pillar guard.

Rejects:
  * "100% original composition" (dishonest where AI-assisted)
  * duplicate titles across marketplaces
  * fake usage-rights claims ("free for any use" where not licensed)
  * content-ID flagged tracks (checked upstream; this just recognises the flag)
"""
from __future__ import annotations

from shared.logging import get_logger

from src.metadata import metadata_generator

log = get_logger("bot20.validators.anti_pillar")

_BANNED_PHRASES = (
    "100% original",
    "fully original",
    "free for any use",
    "free for all uses",
    "completely copyright free",
    "no restrictions",
)


def _text_ok(text: str) -> bool:
    low = text.lower()
    for b in _BANNED_PHRASES:
        if b in low:
            log.info("reject_banned", extra={"phrase": b})
            return False
    return True


def listing_ok(listing: metadata_generator.Listing) -> bool:
    if not _text_ok(listing.title) or not _text_ok(listing.description):
        return False
    if metadata_generator.title_duplicate(listing.marketplace, listing.title):
        log.info("reject_dup_title", extra={"title": listing.title, "m": listing.marketplace})
        return False
    return True


def content_id_ok(track: dict) -> bool:
    """Hard gate — any track flagged by content-ID upstream is rejected."""
    if track.get("content_id_match"):
        log.info("reject_content_id", extra={"track_id": str(track.get("id"))})
        return False
    return True


__all__ = ["listing_ok", "content_id_ok"]
