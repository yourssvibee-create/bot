"""Mint affiliate links per (product, account) pair.

Preferred: TTS Affiliate API `showcase.add_item` → returns share_url.
Fallback: Playwright against TTS Creator Center "Add to showcase" flow.
"""
from __future__ import annotations

import httpx

from shared.config import get
from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot12.affiliate.minter")


def mint_for(*, product_id: str, account_handle: str) -> str:
    row = fetch_one(
        """
        SELECT short_url FROM bot12_affiliate_links
        WHERE product_id = %s AND account_handle = %s
        """,
        (product_id, account_handle),
    )
    if row and row.get("short_url"):
        return row["short_url"]

    p = fetch_one(
        "SELECT tts_product_id, market, product_url FROM bot12_products WHERE id = %s",
        (product_id,),
    )
    if not p:
        raise RuntimeError(f"product {product_id} not found")

    short = _mint_via_api(tts_id=p["tts_product_id"], account=account_handle, market=p["market"])
    if not short:
        short = _mint_via_playwright(tts_id=p["tts_product_id"], account=account_handle, market=p["market"])
    if not short:
        raise RuntimeError(
            f"could not mint affiliate link for {p['tts_product_id']} on {account_handle}"
        )
    execute(
        """
        INSERT INTO bot12_affiliate_links(product_id, account_handle, short_url)
        VALUES (%s, %s, %s)
        ON CONFLICT (product_id, account_handle) DO UPDATE SET short_url = EXCLUDED.short_url
        """,
        (product_id, account_handle, short),
    )
    return short


def _mint_via_api(*, tts_id: str, account: str, market: str) -> str | None:
    if not _cfg.has_tts_api():
        return None
    token = get("BOT12_TTS_AFFILIATE_TOKEN")
    shop_id = get("BOT12_TTS_AFFILIATE_SHOP_ID")
    try:
        r = httpx.post(
            "https://affiliate.tiktokshop.com/api/v1/showcase/add",
            headers={"Authorization": f"Bearer {token}"},
            json={
                "product_id": tts_id,
                "shop_id": shop_id,
                "creator_handle": account,
                "region": market.upper(),
            },
            timeout=20,
        )
        r.raise_for_status()
        return r.json().get("share_url")
    except Exception as e:  # noqa: BLE001
        log.warning("mint api failed for %s/%s: %s", tts_id, account, e)
        return None


def _mint_via_playwright(*, tts_id: str, account: str, market: str) -> str | None:
    try:
        from shared.session_store import load_session  # type: ignore[import-not-found]
        from shared.playwright_base import tts_add_to_showcase  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return None
    try:
        session = load_session(platform="tiktok_shop", account_tag=account)
    except Exception:  # noqa: BLE001
        return None
    try:
        return tts_add_to_showcase(session=session, tts_product_id=tts_id, market=market)
    except Exception as e:  # noqa: BLE001
        log.warning("mint playwright failed for %s/%s: %s", tts_id, account, e)
        return None
