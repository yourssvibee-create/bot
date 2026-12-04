"""Compose Etsy listing payload: SEO title, 13 tags, templated description."""
from __future__ import annotations

from typing import Any

from src import llm


def compose(*, niche: str, concept: str, keywords: list[str],
            product_types: list[str], price_usd: float,
            printify_image_urls: list[str]) -> dict[str, Any]:
    title = llm.listing_title(niche, concept, keywords)
    tags = llm.listing_tags(niche, concept, keywords)
    description = llm.listing_description(niche, concept, product_types)
    return {
        "title": title[:140],
        "description": description,
        "tags": tags,
        "price": round(price_usd, 2),
        "quantity": 999,
        "who_made": "i_did",
        "when_made": "made_to_order",
        "taxonomy_id": 1215,  # "Clothing > Unisex Adult Clothing > Tops & Tees > T-Shirts"
        "is_digital": False,
        "shipping_template_id": None,  # set per-shop
        "image_urls": printify_image_urls,  # convenience field, not Etsy-native
    }
