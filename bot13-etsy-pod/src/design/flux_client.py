"""Flux via HuggingFace Inference API. Writes PNG to local assets/
and returns the path (uploader is the caller's job).
"""
from __future__ import annotations

import os
import time
import uuid
from pathlib import Path

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.logging import get_logger

log = get_logger("bot13.flux")

HF_MODEL = os.environ.get("BOT13_FLUX_MODEL", "black-forest-labs/FLUX.1-dev")
HF_ENDPOINT = f"https://api-inference.huggingface.co/models/{HF_MODEL}"
PRINT_W, PRINT_H = 4500, 5400  # Etsy-recommended print size

ASSETS_DIR = Path(__file__).resolve().parents[2] / "output" / "designs"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


@retry(stop=stop_after_attempt(4), wait=wait_exponential(multiplier=2, min=4, max=60))
def generate(prompt: str, *, width: int = PRINT_W, height: int = PRINT_H) -> Path:
    token = os.environ.get("HUGGINGFACE_API_KEY")
    if not token:
        raise RuntimeError("HUGGINGFACE_API_KEY not set")

    with httpx.Client(timeout=180.0) as client:
        resp = client.post(
            HF_ENDPOINT,
            headers={"Authorization": f"Bearer {token}", "Accept": "image/png"},
            json={
                "inputs": prompt,
                "parameters": {"width": width, "height": height, "guidance_scale": 3.5},
            },
        )
        if resp.status_code == 503:
            log.info("HF model warming up, retrying…")
            time.sleep(10)
            raise httpx.HTTPStatusError("warming", request=resp.request, response=resp)
        resp.raise_for_status()

    out = ASSETS_DIR / f"{uuid.uuid4().hex}.png"
    out.write_bytes(resp.content)
    log.info("generated %s (%d bytes)", out.name, len(resp.content))
    return out
