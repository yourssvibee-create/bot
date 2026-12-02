"""Flux renderer via HuggingFace Inference API.

Reuses the shared `HUGGINGFACE_API_KEY`. Returns the raw PNG bytes plus
dimensions; the orchestrator writes them to `assets/` and records the
path on `bot17_images`. Fails soft — on HF 503/timeouts the caller gets
RenderResult(ok=False, …) and the row is marked rejected.
"""
from __future__ import annotations

import base64
import random
from dataclasses import dataclass
from pathlib import Path

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from shared.config import get
from shared.logging import get_logger

from src.config import flux_model

log = get_logger("bot17.render.flux")

_HF_BASE = "https://api-inference.huggingface.co/models"


@dataclass
class RenderResult:
    ok: bool
    asset_path: str | None
    width: int
    height: int
    seed: int
    error: str | None = None


def render(prompt: str, negative_prompt: str, *,
           out_dir: str | Path, out_name: str,
           width: int = 1536, height: int = 1536,
           seed: int | None = None) -> RenderResult:
    """One Flux generation. 1536² is Flux's sweet spot; upscaler pushes to 4K."""
    seed = seed if seed is not None else random.randint(1, 2**31 - 1)
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{out_name}.png"

    try:
        png = _hf_call(prompt, negative_prompt, width, height, seed)
    except Exception as e:
        log.warning("bot17.render.fail", extra={"err": str(e), "name": out_name})
        return RenderResult(ok=False, asset_path=None, width=0, height=0, seed=seed, error=str(e))

    path.write_bytes(png)
    w, h = _probe_dims(png)
    return RenderResult(ok=True, asset_path=str(path), width=w, height=h, seed=seed)


@retry(
    retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException)),
    stop=stop_after_attempt(4),
    wait=wait_exponential(multiplier=2, min=4, max=60),
    reraise=True,
)
def _hf_call(prompt: str, negative_prompt: str, w: int, h: int, seed: int) -> bytes:
    key = get("HUGGINGFACE_API_KEY", required=True)
    model = flux_model()
    url = f"{_HF_BASE}/{model}"
    payload = {
        "inputs": prompt,
        "parameters": {
            "negative_prompt": negative_prompt,
            "width": w,
            "height": h,
            "num_inference_steps": 28,
            "guidance_scale": 3.5,
            "seed": seed,
        },
        "options": {"wait_for_model": True},
    }
    with httpx.Client(timeout=180.0) as c:
        r = c.post(url, headers={"Authorization": f"Bearer {key}"}, json=payload)
        if r.status_code == 503:
            # HF cold-start — tenacity will retry.
            raise httpx.HTTPError("hf_cold_start")
        r.raise_for_status()
        ctype = r.headers.get("content-type", "")
        if "image/" in ctype:
            return r.content
        # Some HF endpoints return base64 JSON.
        body = r.json()
        if isinstance(body, list) and body and "generated_image" in body[0]:
            return base64.b64decode(body[0]["generated_image"])
        raise httpx.HTTPError(f"unexpected_hf_response: {str(body)[:200]}")


def _probe_dims(png: bytes) -> tuple[int, int]:
    """PNG header-only dim probe (no Pillow import needed on hot path)."""
    if len(png) < 24 or png[:8] != b"\x89PNG\r\n\x1a\n":
        return (0, 0)
    import struct
    w, h = struct.unpack(">II", png[16:24])
    return (int(w), int(h))
