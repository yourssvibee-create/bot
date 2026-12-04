"""Build Printify product payloads per product_type.

Blueprints / print-provider IDs are stored per product_type. These are
sane defaults; swap the IDs in CATALOG once the shop is linked and we
know which print provider the user wants.
"""
from __future__ import annotations

from typing import Any

# (blueprint_id, print_provider_id, base_price_cents, variant_ids_sample)
CATALOG: dict[str, dict[str, Any]] = {
    "shirt":   {"blueprint_id": 384, "print_provider_id": 1,  "price_cents": 2499, "variants": []},
    "mug":     {"blueprint_id": 68,  "print_provider_id": 9,  "price_cents": 1899, "variants": []},
    "tote":    {"blueprint_id": 5,   "print_provider_id": 1,  "price_cents": 2199, "variants": []},
    "poster":  {"blueprint_id": 97,  "print_provider_id": 2,  "price_cents": 1899, "variants": []},
    "sticker": {"blueprint_id": 358, "print_provider_id": 2,  "price_cents": 499,  "variants": []},
}


def build_payload(*, title: str, description: str, tags: list[str],
                  image_id: str, product_type: str,
                  price_cents: int | None = None) -> dict[str, Any]:
    cfg = CATALOG[product_type]
    price = price_cents if price_cents is not None else cfg["price_cents"]
    return {
        "title": title[:140],
        "description": description,
        "blueprint_id": cfg["blueprint_id"],
        "print_provider_id": cfg["print_provider_id"],
        "tags": tags[:13],
        "variants": [
            {"id": v, "price": price, "is_enabled": True} for v in cfg["variants"]
        ],
        "print_areas": [
            {
                "variant_ids": cfg["variants"],
                "placeholders": [
                    {"position": "front",
                     "images": [{"id": image_id, "x": 0.5, "y": 0.5, "scale": 1.0, "angle": 0}]}
                ],
            }
        ],
    }
