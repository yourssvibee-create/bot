"""Real-ESRGAN upscale pass via HuggingFace Inference.

Only runs when the rendered image's long edge is below the configured
threshold (default 3840px — enough for Adobe/Shutterstock 4K minimums).
Soft-fails: on upscale error the original file is kept and the caller
decides whether to reject the image for being under-size.
"""
from __future__ import annotations

from pathlib import Path

import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from shared.config import get
from shared.logging import get_logger

from src.config import upscale_threshold_px
from .flux import _probe_dims

log = get_logger("bot17.render.upscaler")

_UPSCALE_MODEL = "ai-forever/Real-ESRGAN"
_HF_BASE = "https://api-inference.huggingface.co/models"


def ensure_min_edge(path: str | Path) -> tuple[int, int]:
    """Returns final (w, h) after optional upscale."""
    path = Path(path)
    w, h = _probe_dims(path.read_bytes())
    long_edge = max(w, h)
    threshold = upscale_threshold_px()
    if long_edge >= threshold or long_edge == 0:
        return (w, h)

    try:
        new_png = _hf_upscale(path.read_bytes())
    except Exception as e:
        log.warning("bot17.upscale.fail", extra={"path": str(path), "err": str(e)})
        return (w, h)

    path.write_bytes(new_png)
    nw, nh = _probe_dims(new_png)
    log.info("bot17.upscale.ok", extra={"path": str(path), "from": (w, h), "to": (nw, nh)})
    return (nw, nh)


@retry(
    retry=retry_if_exception_type((httpx.HTTPError, httpx.TimeoutException)),
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=2, min=4, max=40),
    reraise=True,
)
def _hf_upscale(png: bytes) -> bytes:
    key = get("HUGGINGFACE_API_KEY", required=True)
    url = f"{_HF_BASE}/{_UPSCALE_MODEL}"
    with httpx.Client(timeout=240.0) as c:
        r = c.post(
            url,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/octet-stream"},
            content=png,
        )
        if r.status_code == 503:
            raise httpx.HTTPError("hf_cold_start")
        r.raise_for_status()
        if "image/" not in r.headers.get("content-type", ""):
            raise httpx.HTTPError(f"unexpected_upscale_response: {r.text[:120]}")
        return r.content
