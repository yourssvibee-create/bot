"""Enrich scraped products with missing fields (Firecrawl scrape of product
URL for description, images, additional metadata).
"""
from __future__ import annotations

from shared.config import get, is_placeholder
from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot12.discover.enrich")


def enrich_new() -> int:
    """Pull public descriptions for rows missing title or cover_image_url."""
    rows = fetch_all(
        """
        SELECT id, product_url FROM bot12_products
        WHERE (title IS NULL OR cover_image_url IS NULL)
          AND product_url IS NOT NULL AND product_url <> ''
          AND scraped_at > NOW() - INTERVAL '1 day'
        LIMIT 50
        """
    )
    if not rows:
        return 0
    key = get("FIRECRAWL_API_KEY")
    if is_placeholder(key):
        return 0
    import httpx
    updated = 0
    with httpx.Client(timeout=30) as cx:
        for row in rows:
            try:
                r = cx.post(
                    "https://api.firecrawl.dev/v1/scrape",
                    headers={"Authorization": f"Bearer {key}"},
                    json={"url": row["product_url"], "formats": ["markdown"]},
                )
                if r.status_code != 200:
                    continue
                md = (r.json().get("data") or {}).get("markdown") or ""
                title = _extract_title(md)
                execute(
                    "UPDATE bot12_products SET title = COALESCE(title, %s) WHERE id = %s",
                    (title, row["id"]),
                )
                updated += 1
            except Exception as e:  # noqa: BLE001
                log.debug("enrich %s failed: %s", row["id"], e)
                continue
    return updated


def _extract_title(md: str) -> str | None:
    for line in (md or "").splitlines():
        line = line.strip()
        if line.startswith("# "):
            return line[2:].strip()[:200]
    return None
