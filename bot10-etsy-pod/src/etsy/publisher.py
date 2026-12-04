"""Etsy publish gate. Hard kill-switch + Telegram approval gate."""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg, notify
from src.etsy import client as _etsy, listing_composer

log = get_logger("bot10.publisher")


def publish_approved_design(design_id: str) -> int:
    """Called after Telegram approve. Returns the new etsy_listing_id.
    Raises PermissionError when BOT10_LISTING_LIVE != true.
    """
    if not _cfg.listing_live():
        raise PermissionError("BOT10_LISTING_LIVE is false; refusing to publish")

    design = fetch_one(
        "select d.*, n.slug as niche_slug from bot10_designs d "
        "left join bot10_niches n on n.id = d.niche_id "
        "where d.id = %s",
        (design_id,),
    )
    if not design or design["status"] != "approved":
        raise RuntimeError(f"design {design_id} not in approved state")

    payload = listing_composer.compose(
        niche=design["niche_slug"] or "general",
        concept=design.get("concept") or "",
        keywords=[],
        product_types=["shirt", "mug", "tote", "poster"],
        price_usd=24.99,
        printify_image_urls=[],
    )
    resp = _etsy.create_listing(payload)
    listing_id = int(resp["listing_id"])
    _etsy.publish_listing(listing_id)

    execute(
        """
        update bot10_listings
           set etsy_listing_id = %s, status = 'live', published_at = now(),
               title = %s, tags = %s, price_usd = %s
         where design_id = %s
        """,
        (listing_id, payload["title"], payload["tags"],
         payload["price"], design_id),
    )
    execute("update bot10_designs set status = 'listed' where id = %s", (design_id,))

    etsy_url = f"https://www.etsy.com/listing/{listing_id}"
    notify.listing_live_card(design_id, etsy_url, ["shirt", "mug", "tote", "poster"])
    return listing_id
