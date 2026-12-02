"""Fetch mockup image URLs from a Printify product's response."""
from __future__ import annotations

from typing import Any


def extract_mockup_urls(product_response: dict[str, Any], *, limit: int = 4) -> list[str]:
    images = product_response.get("images") or []
    urls = [img.get("src") for img in images if img.get("src")]
    return urls[:limit]
