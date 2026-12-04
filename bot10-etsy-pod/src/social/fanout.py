"""Fan-out orchestrator. Consumes 'live' listings that have no social
posts yet, creates copy variants, routes to each channel, records
rows in bot10_social_posts.

Honors BOT10_SOCIAL_LIVE (default false → dry-run: log payload only).
"""
from __future__ import annotations

import json
from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src.social import copy_variants, facebook, instagram, pinterest, tiktok, twitter

log = get_logger("bot10.social.fanout")


def fanout_pending(limit: int = 20) -> dict[str, int]:
    rows = fetch_all(
        """
        select l.id, l.title, l.etsy_listing_id, n.slug as niche_slug,
               d.concept
          from bot10_listings l
          join bot10_designs d on d.id = l.design_id
          left join bot10_niches n on n.id = d.niche_id
         where l.status = 'live'
           and l.published_at > now() - interval '7 days'
           and not exists (
             select 1 from bot10_social_posts s where s.listing_id = l.id
           )
         order by l.published_at desc
         limit %s
        """,
        (limit,),
    )
    stats = {"queued": 0, "posted": 0, "skipped_dry_run": 0, "failed": 0}

    for l in rows:
        listing_url = f"https://www.etsy.com/listing/{l['etsy_listing_id']}"
        niche = l["niche_slug"] or "general"
        copy = copy_variants.build_all(niche=niche, concept=l["concept"] or "", listing_url=listing_url)

        for channel, text in copy.items():
            _enqueue_post(l["id"], channel, text)
            stats["queued"] += 1

            if not _cfg.social_live():
                _mark(l["id"], channel, "skipped_dry_run", copy=text)
                stats["skipped_dry_run"] += 1
                continue

            try:
                _dispatch_channel(channel, l, text)
                _mark(l["id"], channel, "posted", copy=text)
                stats["posted"] += 1
            except Exception as e:
                log.exception("fanout %s failed for listing %s: %s", channel, l["id"], e)
                _mark(l["id"], channel, "failed", copy=text, error=str(e)[:400])
                stats["failed"] += 1

    return stats


def _enqueue_post(listing_id: str, channel: str, copy_text: str) -> None:
    execute(
        """
        insert into bot10_social_posts (listing_id, channel, variant, copy_used, status)
        values (%s, %s, %s, %s, 'queued')
        """,
        (listing_id, channel, f"{channel}_default", copy_text),
    )


def _mark(listing_id: str, channel: str, status: str,
          *, copy: str = "", error: str = "") -> None:
    execute(
        """
        update bot10_social_posts
           set status = %s,
               posted_at = case when %s = 'posted' then now() else posted_at end,
               error_message = nullif(%s, '')
         where listing_id = %s and channel = %s and status = 'queued'
        """,
        (status, status, error, listing_id, channel),
    )


def _dispatch_channel(channel: str, listing: dict[str, Any], text: str) -> None:
    # Image URL placeholder — real code reads from bot10_listings.printify_product_ids
    image_url = ""
    if channel == "pinterest":
        pinterest.create_pin(niche_slug=listing.get("niche_slug", "general"),
                             title=listing["title"], description=text,
                             image_url=image_url,
                             link=f"https://www.etsy.com/listing/{listing['etsy_listing_id']}")
    elif channel == "instagram":
        instagram.post_carousel([image_url], text)
    elif channel == "tiktok":
        tiktok.post_video(image_url, text)  # video_url populated once Reel renderer wired
    elif channel == "twitter":
        twitter.post_tweet(text, image_url)
    elif channel == "facebook":
        facebook.post_photo(image_url, text)
    else:
        raise RuntimeError(f"unknown channel {channel}")
