"""TikTok Shop trending feed scraper.

Uses TTS Affiliate API if BOT16_TTS_AFFILIATE_TOKEN is set; otherwise
falls back to mobile Playwright against the TTS Creator Center.
"""
from __future__ import annotations

import re

import httpx

from shared.config import get
from shared.logging import get_logger

from src import config as _cfg
from . import RawProduct

log = get_logger("bot16.discover.tts")


def scrape(*, market: str, limit: int = 50) -> list[RawProduct]:
    if _cfg.has_tts_api():
        return _via_api(market=market, limit=limit)
    return _via_playwright(market=market, limit=limit)


def _via_api(*, market: str, limit: int) -> list[RawProduct]:
    token = get("BOT16_TTS_AFFILIATE_TOKEN")
    shop_id = get("BOT16_TTS_AFFILIATE_SHOP_ID")
    if not token or not shop_id:
        return []
    try:
        r = httpx.get(
            f"https://affiliate.tiktokshop.com/api/v1/trending/products",
            params={"region": market.upper(), "limit": limit, "shop_id": shop_id},
            headers={"Authorization": f"Bearer {token}"},
            timeout=30,
        )
        r.raise_for_status()
    except Exception as e:  # noqa: BLE001
        log.warning("tts api %s failed: %s", market, e)
        return []
    out: list[RawProduct] = []
    for item in r.json().get("data", []):
        out.append(
            RawProduct(
                tts_product_id=str(item["product_id"]),
                market=market,
                product_url=item.get("product_url") or "",
                cover_image_url=item.get("cover"),
                title=item.get("title"),
                price=_to_float(item.get("price")),
                commission_pct=_to_float(item.get("commission_rate")),
                orders_7d=item.get("orders_7d"),
                seller_shop_id=str(item.get("seller_shop_id") or ""),
                creators_already_pushing=item.get("creators_count"),
            )
        )
    return out


def _via_playwright(*, market: str, limit: int) -> list[RawProduct]:
    """Mobile Playwright fallback — uses Bot 6 session store if configured."""
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
        from shared.playwright_base import tts_trending_feed  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        log.info("tts_trending: playwright helpers unavailable")
        return []
    try:
        session = load_session(platform="tiktok_shop", account_tag="bot16-primary")
    except Exception:  # noqa: BLE001
        return []
    try:
        feed = tts_trending_feed(session=session, market=market, limit=limit)
    except Exception as e:  # noqa: BLE001
        log.warning("tts_trending playwright %s failed: %s", market, e)
        return []
    out: list[RawProduct] = []
    for item in feed:
        out.append(
            RawProduct(
                tts_product_id=str(item["product_id"]),
                market=market,
                product_url=item["product_url"],
                cover_image_url=item.get("cover"),
                title=item.get("title"),
                price=_to_float(item.get("price")),
                commission_pct=_to_float(item.get("commission_rate")),
                orders_7d=item.get("orders_7d"),
                seller_shop_id=str(item.get("seller_shop_id") or ""),
            )
        )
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
