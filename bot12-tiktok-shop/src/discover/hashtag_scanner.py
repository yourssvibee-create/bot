"""Hashtag velocity scanner — watches high-signal tags for products going
viral before they hit the main trending feed.
"""
from __future__ import annotations

import re

from shared.logging import get_logger

from . import RawProduct

log = get_logger("bot12.discover.hashtag")

HASHTAGS = [
    "tiktokmademebuyit", "tiktokshopfinds", "tiktokshophaul",
    "amazonfinds", "musthaveproducts", "productreview",
]


def scrape(*, market: str, limit: int = 30) -> list[RawProduct]:
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
        from shared.playwright_base import tiktok_hashtag_products  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return []
    try:
        session = load_session(platform="tiktok", account_tag="bot12-primary")
    except Exception:  # noqa: BLE001
        return []
    out: list[RawProduct] = []
    per_tag = max(1, limit // max(1, len(HASHTAGS)))
    for tag in HASHTAGS:
        try:
            items = tiktok_hashtag_products(session=session, hashtag=tag, limit=per_tag)
        except Exception as e:  # noqa: BLE001
            log.warning("hashtag #%s failed: %s", tag, e)
            continue
        for item in items:
            pid = item.get("product_id")
            if not pid:
                continue
            out.append(
                RawProduct(
                    tts_product_id=str(pid),
                    market=market,
                    product_url=item.get("product_url") or "",
                    cover_image_url=item.get("cover"),
                    title=item.get("title"),
                    price=_to_float(item.get("price")),
                    commission_pct=_to_float(item.get("commission_rate")),
                    orders_7d=item.get("orders_7d"),
                    creators_already_pushing=item.get("creators_count"),
                )
            )
            if len(out) >= limit:
                return out
    return out


def _to_float(v):
    if v is None:
        return None
    try:
        if isinstance(v, str):
            m = re.search(r"[\d.]+", v)
            return float(m.group(0)) if m else None
        return float(v)
    except (TypeError, ValueError):
        return None
