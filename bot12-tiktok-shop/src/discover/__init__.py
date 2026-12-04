"""Discover phase — scrape TikTok Shop trending + hashtag feeds, enrich,
upsert bot12_products.
"""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot12.discover")


@dataclass
class RawProduct:
    tts_product_id: str
    market: str
    product_url: str
    cover_image_url: str | None = None
    title: str | None = None
    price: float | None = None
    commission_pct: float | None = None
    orders_7d: int | None = None
    seller_shop_id: str | None = None
    creators_already_pushing: int | None = None

    @property
    def commission_absolute(self) -> float | None:
        if self.price is not None and self.commission_pct is not None:
            return round(self.price * self.commission_pct, 2)
        return None

    def as_row(self) -> dict[str, Any]:
        d = asdict(self)
        d["commission_absolute"] = self.commission_absolute
        return d


def upsert_product(p: RawProduct) -> str | None:
    if _blocked(p.title or ""):
        execute(
            """
            INSERT INTO bot12_rejected(product_id, reason)
            SELECT id, 'blocked_category' FROM bot12_products
            WHERE tts_product_id = %s
            ON CONFLICT DO NOTHING
            """,
            (p.tts_product_id,),
        )
        return None
    row = fetch_one(
        """
        INSERT INTO bot12_products
          (tts_product_id, market, product_url, cover_image_url, title, price,
           commission_pct, commission_absolute, orders_7d, seller_shop_id,
           creators_already_pushing, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,'new')
        ON CONFLICT (tts_product_id) DO UPDATE SET
          price             = COALESCE(EXCLUDED.price, bot12_products.price),
          commission_pct    = COALESCE(EXCLUDED.commission_pct, bot12_products.commission_pct),
          commission_absolute = COALESCE(EXCLUDED.commission_absolute, bot12_products.commission_absolute),
          orders_7d         = COALESCE(EXCLUDED.orders_7d, bot12_products.orders_7d),
          creators_already_pushing = COALESCE(EXCLUDED.creators_already_pushing, bot12_products.creators_already_pushing),
          cover_image_url   = COALESCE(EXCLUDED.cover_image_url, bot12_products.cover_image_url),
          scraped_at        = NOW()
        RETURNING id
        """,
        (
            p.tts_product_id, p.market, p.product_url, p.cover_image_url,
            p.title, p.price, p.commission_pct, p.commission_absolute,
            p.orders_7d, p.seller_shop_id, p.creators_already_pushing,
        ),
    )
    return str(row["id"]) if row else None


def _blocked(text: str) -> bool:
    low = text.lower()
    for pat in _cfg.BLOCKED_CATEGORY_PATTERNS:
        if re.search(pat, low):
            return True
    return False


def run_all(per_market: int = 50) -> dict[str, int]:
    """Walk every market + every hashtag scanner, report counts inserted."""
    from . import hashtag_scanner, tts_trending

    results: dict[str, int] = {}
    for market in _cfg.markets():
        count = 0
        for mod in (tts_trending, hashtag_scanner):
            try:
                products = mod.scrape(market=market, limit=per_market)
            except Exception as e:  # noqa: BLE001
                log.exception("discover.%s(%s) failed: %s", mod.__name__, market, e)
                continue
            for p in products:
                if upsert_product(p):
                    count += 1
        results[market] = count
        log.info("discover: market=%s inserted=%d", market, count)
    return results
