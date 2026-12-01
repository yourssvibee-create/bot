"""Image + video generation for product listings.

Flux (HF) for images, Wan 3.0 (HF) for 15-sec video. Writes to
`output/<product_id>/assets/`. Placeholder fallback when no HF key.
"""
from __future__ import annotations

from pathlib import Path

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.assets")

HF_FLUX = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
HF_WAN = "https://api-inference.huggingface.co/models/Wan-AI/Wan3.0-Preview"


def _hf_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {get('HUGGINGFACE_API_KEY') or ''}"}


def _placeholder_png(out: Path, caption: str) -> Path:
    from PIL import Image, ImageDraw
    out.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1024, 1024), (240, 240, 240))
    ImageDraw.Draw(img).text((40, 40), caption[:80], fill=(60, 60, 60))
    img.save(out, "PNG")
    return out


def generate_images(product_title: str, out_dir: Path, *, n: int = 3) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    if is_placeholder(get("HUGGINGFACE_API_KEY")):
        return [_placeholder_png(out_dir / f"img_{i}.png", product_title) for i in range(n)]
    paths: list[Path] = []
    for i in range(n):
        prompt = f"Lifestyle product photography of: {product_title}. Clean background, soft daylight. Variation {i+1}."
        try:
            r = httpx.post(HF_FLUX, headers=_hf_headers(), json={"inputs": prompt}, timeout=60)
            if r.status_code != 200:
                paths.append(_placeholder_png(out_dir / f"img_{i}.png", product_title))
                continue
            p = out_dir / f"img_{i}.png"
            p.write_bytes(r.content)
            paths.append(p)
        except Exception as e:  # noqa: BLE001
            log.warning("flux image %d failed: %s", i, e)
            paths.append(_placeholder_png(out_dir / f"img_{i}.png", product_title))
    return paths


def generate_video(product_title: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    if is_placeholder(get("HUGGINGFACE_API_KEY")):
        out.write_bytes(b"")  # placeholder zero-byte file
        return out
    try:
        r = httpx.post(
            HF_WAN,
            headers=_hf_headers(),
            json={"inputs": f"15 second product demo of: {product_title}, soft lighting, no text"},
            timeout=120,
        )
        if r.status_code == 200:
            out.write_bytes(r.content)
        else:
            log.warning("wan video %s: %s", r.status_code, r.text[:200])
            out.write_bytes(b"")
    except Exception as e:  # noqa: BLE001
        log.warning("wan video failed: %s", e)
        out.write_bytes(b"")
    return out
