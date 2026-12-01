"""Portfolio assets for a gig: Flux Schnell images (via HuggingFace) + a
short Pixabay B-roll + Gemini Veo signature shot(s) + Edge-TTS voiceover.

Everything saves to a per-gig folder under ./output/gig_<id>/.
"""
from __future__ import annotations

import asyncio
import os
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from uuid import UUID

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot14.gig_builder.assets")

OUTPUT_ROOT = Path("./output")

# Reuse Bot 2's pixabay client without re-importing its env. We only need
# the free API endpoint; the key is PIXABAY_API_KEY (shared across bots).
PIXABAY_VIDEO_URL = "https://pixabay.com/api/videos/"
PIXABAY_IMG_URL = "https://pixabay.com/api/"

# HuggingFace Flux Schnell is a hosted inference endpoint.
HF_FLUX_URL = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"

# Gemini Veo (video) — v1beta preview; signature shots only (slow + expensive).
GEMINI_VEO_URL = "https://generativelanguage.googleapis.com/v1beta/models/veo-3.0-generate-preview:generateVideo"


@dataclass
class GigAssets:
    gig_dir: Path
    images: list[Path] = field(default_factory=list)
    broll_video: Optional[Path] = None
    signature_video: Optional[Path] = None
    voiceover: Optional[Path] = None


def generate(gig_id: UUID | str, *, category: str, portfolio_prompts: list[str], voiceover_script: Optional[str] = None) -> GigAssets:
    gig_dir = OUTPUT_ROOT / f"gig_{gig_id}"
    gig_dir.mkdir(parents=True, exist_ok=True)
    assets = GigAssets(gig_dir=gig_dir)

    for i, prompt in enumerate(portfolio_prompts[:5]):
        path = _flux_image(prompt, gig_dir / f"portfolio_{i+1}.png")
        if path:
            assets.images.append(path)

    assets.broll_video = _pixabay_video(category, gig_dir / "broll.mp4")

    if not is_placeholder(get("BOT14_GEMINI_API_KEY")):
        assets.signature_video = _gemini_veo(
            prompt=f"A clean product shot related to {category}, 4 seconds, cinematic.",
            out=gig_dir / "signature.mp4",
        )

    if voiceover_script:
        assets.voiceover = asyncio.run(_edge_tts(voiceover_script, gig_dir / "voiceover.mp3"))

    # Fiverr compliance pass — resize/recompress every asset so uploads don't
    # get silently rejected by Fiverr's client-side validators (image <5MB/1280px,
    # video <50MB/60s/H.264).
    from src.gig_builder import fiverr_compliance as fc
    videos = [v for v in (assets.broll_video, assets.signature_video) if v]
    new_imgs, new_vids = fc.enforce_all(assets.images, videos)
    assets.images = new_imgs
    assets.broll_video = new_vids[0] if new_vids else None
    assets.signature_video = new_vids[1] if len(new_vids) > 1 else None

    log.info("assets.generated gig=%s dir=%s images=%d video=%s", gig_id, gig_dir, len(assets.images), bool(assets.broll_video))
    return assets


def _flux_image(prompt: str, out: Path) -> Optional[Path]:
    key = get("HUGGINGFACE_API_KEY")
    if not key or is_placeholder(key):
        return None
    try:
        r = httpx.post(HF_FLUX_URL, headers={"Authorization": f"Bearer {key}"}, json={"inputs": prompt}, timeout=120)
        if r.status_code >= 400:
            log.warning("flux.http status=%s body=%s", r.status_code, r.text[:200])
            return None
        out.write_bytes(r.content)
        return out
    except Exception as e:
        log.warning("flux.exc err=%s", e)
        return None


def _pixabay_video(query: str, out: Path) -> Optional[Path]:
    key = get("PIXABAY_API_KEY")
    if not key or is_placeholder(key):
        return None
    try:
        with httpx.Client(timeout=30) as c:
            r = c.get(PIXABAY_VIDEO_URL, params={"key": key, "q": query, "per_page": 10})
            r.raise_for_status()
            hits = r.json().get("hits", [])
            if not hits:
                return None
            medium = (hits[0].get("videos") or {}).get("medium") or {}
            url = medium.get("url")
            if not url:
                return None
            v = c.get(url, timeout=60)
            v.raise_for_status()
            out.write_bytes(v.content)
            return out
    except Exception as e:
        log.warning("pixabay.exc err=%s", e)
        return None


def _gemini_veo(prompt: str, out: Path) -> Optional[Path]:
    """Veo's preview API is rate-limited; we fire-and-forget and skip on error."""
    key = get("BOT14_GEMINI_API_KEY")
    if not key or is_placeholder(key):
        return None
    try:
        r = httpx.post(
            GEMINI_VEO_URL,
            params={"key": key},
            json={"prompt": {"text": prompt}, "config": {"durationSeconds": 4, "aspectRatio": "16:9"}},
            timeout=120,
        )
        if r.status_code >= 400:
            log.info("veo.http status=%s body=%s", r.status_code, r.text[:200])
            return None
        data = r.json()
        # Veo preview returns an operation; a real impl polls it. For scaffold, we save the operation id.
        op_id = (data.get("name") or data.get("operation") or "")
        if op_id:
            (out.with_suffix(".veo_operation.txt")).write_text(op_id, encoding="utf-8")
            log.info("veo.operation_submitted id=%s", op_id)
        return None  # Video returned async; poller fills it in later.
    except Exception as e:
        log.warning("veo.exc err=%s", e)
        return None


async def _edge_tts(script: str, out: Path) -> Optional[Path]:
    try:
        import edge_tts  # type: ignore
    except ImportError:
        log.info("edge_tts.not_installed")
        return None
    try:
        voice = "en-US-GuyNeural"
        tts = edge_tts.Communicate(script, voice)
        await tts.save(str(out))
        return out
    except Exception as e:
        log.warning("edge_tts.exc err=%s", e)
        return None
