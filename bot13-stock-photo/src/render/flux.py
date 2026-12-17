"""Flux renderer — now routed through `shared.media.image_pool`.

Rotates across all HuggingFace pool keys, falls back to Cloudflare
Workers AI, and finally Pollinations.ai. Fails soft — on total pool
exhaustion the caller gets RenderResult(ok=False, …) and the row is
marked rejected.
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from pathlib import Path

from shared.logging import get_logger
from shared.media import generate_image, ImageError

log = get_logger("bot13.render.flux")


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
        png = generate_image(
            prompt,
            width=width,
            height=height,
            negative_prompt=negative_prompt,
            seed=seed,
        )
    except ImageError as e:
        log.warning("bot13.render.fail", extra={"err": str(e), "name": out_name})
        return RenderResult(ok=False, asset_path=None, width=0, height=0, seed=seed, error=str(e))

    path.write_bytes(png)
    w, h = _probe_dims(png)
    return RenderResult(ok=True, asset_path=str(path), width=w, height=h, seed=seed)


def _probe_dims(png: bytes) -> tuple[int, int]:
    """PNG header-only dim probe (no Pillow import needed on hot path)."""
    if len(png) < 24 or png[:8] != b"\x89PNG\r\n\x1a\n":
        return (0, 0)
    import struct
    w, h = struct.unpack(">II", png[16:24])
    return (int(w), int(h))
