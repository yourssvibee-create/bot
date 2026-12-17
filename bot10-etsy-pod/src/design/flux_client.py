"""Flux POD design generator — pooled via `shared.media.image_pool`.

Rotates across all HuggingFace pool keys, falls back to Cloudflare
Workers AI, then Pollinations.ai. Writes a PNG to `output/designs/`
and returns the path (uploader is the caller's job).
"""
from __future__ import annotations

import uuid
from pathlib import Path

from shared.logging import get_logger
from shared.media import generate_image

log = get_logger("bot10.flux")

PRINT_W, PRINT_H = 4500, 5400  # Etsy-recommended print size

ASSETS_DIR = Path(__file__).resolve().parents[2] / "output" / "designs"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def generate(prompt: str, *, width: int = PRINT_W, height: int = PRINT_H) -> Path:
    png = generate_image(prompt, width=width, height=height)
    out = ASSETS_DIR / f"{uuid.uuid4().hex}.png"
    out.write_bytes(png)
    log.info("generated %s (%d bytes)", out.name, len(png))
    return out
