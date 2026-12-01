"""Thumbnail factory — 6 variants per clip, driven by Pillow.

Strategy: pull 3 frames from the rendered 1080x1920 vertical clip at
25% / 50% / 75% positions (enough spread to catch different facial
expressions / shots), then produce 2 overlay styles per frame:

    style A  —  big top banner + headline (shock / hook text)
    style B  —  bottom red bar + CTA ("WATCH TILL END")

That yields 6 JPGs per clip, one per (frame × style). The hook text
comes from the LLM-generated hook_variants later (Session 5); here we
accept it as input and fall back to a generic brand headline so the
factory is self-contained for smoke tests.

Font: tries bundled DejaVuSans / arialbd / Pillow default in order so
the pipeline survives on a stripped Linux box without manual font setup.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Optional

from PIL import Image, ImageDraw, ImageFont

from shared.logging import get_logger

from src.pipeline.downloader import OUTPUT_ROOT, _ffmpeg_bin

log = get_logger("bot6.thumbnails.factory")

THUMBS_ROOT = OUTPUT_ROOT.parent / "thumbs"
FRAME_POSITIONS = (0.25, 0.50, 0.75)
W, H = 1080, 1920

_DEFAULT_HEADLINES = {
    "viral_clips":    "YOU WON'T BELIEVE THIS",
    "gta6vault":      "GTA 6 LEAK??",
    "controversies":  "HE DIDN'T HOLD BACK",
}
_DEFAULT_CTA = "WATCH TILL END"

_FONT_CANDIDATES = (
    r"C:\Windows\Fonts\arialbd.ttf",
    r"C:\Windows\Fonts\impact.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "/System/Library/Fonts/Helvetica.ttc",
)


def _load_font(size: int) -> ImageFont.ImageFont:
    for path in _FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, size)
        except Exception:  # noqa: BLE001
            continue
    return ImageFont.load_default()


def _extract_frame(video: Path, at_sec: float, out: Path) -> bool:
    ff = _ffmpeg_bin()
    if not ff:
        return False
    out.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ff, "-y", "-loglevel", "error",
        "-ss", f"{at_sec:.2f}",
        "-i", str(video),
        "-frames:v", "1",
        "-q:v", "2",
        str(out),
    ]
    try:
        subprocess.run(cmd, check=True, timeout=60)
        return out.exists() and out.stat().st_size > 0
    except Exception as e:  # noqa: BLE001
        log.warning("frame extract failed at %.2fs: %s", at_sec, e)
        return False


def _fit_text(draw: ImageDraw.ImageDraw, text: str, max_w: int,
              base_size: int) -> ImageFont.ImageFont:
    size = base_size
    while size > 24:
        font = _load_font(size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            return font
        size -= 6
    return _load_font(24)


def _style_a(src: Image.Image, headline: str) -> Image.Image:
    """Yellow top banner with black outlined headline."""
    img = src.copy()
    draw = ImageDraw.Draw(img, "RGBA")
    band_h = 220
    draw.rectangle([0, 60, W, 60 + band_h], fill=(255, 221, 0, 240))
    font = _fit_text(draw, headline, max_w=W - 120, base_size=96)
    bbox = draw.textbbox((0, 0), headline, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (W - tw) // 2
    y = 60 + (band_h - th) // 2 - 10
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        draw.text((x + dx, y + dy), headline, font=font, fill="black")
    draw.text((x, y), headline, font=font, fill="black")
    return img


def _style_b(src: Image.Image, cta: str) -> Image.Image:
    """Red bottom bar + white CTA."""
    img = src.copy()
    draw = ImageDraw.Draw(img, "RGBA")
    band_h = 200
    draw.rectangle([0, H - band_h - 180, W, H - 180], fill=(220, 30, 30, 240))
    font = _fit_text(draw, cta, max_w=W - 120, base_size=96)
    bbox = draw.textbbox((0, 0), cta, font=font)
    tw = bbox[2] - bbox[0]
    th = bbox[3] - bbox[1]
    x = (W - tw) // 2
    y = H - band_h - 180 + (band_h - th) // 2 - 10
    for dx, dy in ((-3, 0), (3, 0), (0, -3), (0, 3)):
        draw.text((x + dx, y + dy), cta, font=font, fill="black")
    draw.text((x, y), cta, font=font, fill="white")
    return img


def build(
    clip_id: str,
    video_path: Path,
    duration_sec: int,
    brand: str,
    headline: Optional[str] = None,
    cta: Optional[str] = None,
) -> List[Path]:
    """Produce 6 thumbnails. Returns list of saved JPG paths (0..6 depending
    on how many frames could be extracted)."""
    THUMBS_ROOT.mkdir(parents=True, exist_ok=True)
    if not video_path.exists() or duration_sec <= 0:
        return []

    headline = (headline or _DEFAULT_HEADLINES.get(brand, "BREAKING")).upper()
    cta = (cta or _DEFAULT_CTA).upper()

    out_paths: list[Path] = []
    for i, pct in enumerate(FRAME_POSITIONS):
        frame_jpg = THUMBS_ROOT / f"{clip_id}_f{i}.jpg"
        if not _extract_frame(video_path, duration_sec * pct, frame_jpg):
            continue
        try:
            src = Image.open(frame_jpg).convert("RGB")
        except Exception as e:  # noqa: BLE001
            log.warning("thumbnail PIL open failed: %s", e)
            continue
        if src.size != (W, H):
            src = src.resize((W, H), Image.LANCZOS)

        for label, styler in (("a", _style_a), ("b", _style_b)):
            out = THUMBS_ROOT / f"{clip_id}_v{i}{label}.jpg"
            img = styler(src, headline if label == "a" else cta)
            img.save(out, "JPEG", quality=88, optimize=True)
            out_paths.append(out)

        try:
            frame_jpg.unlink()
        except Exception:  # noqa: BLE001
            pass

    log.info("thumbnails clip=%s produced=%d", clip_id, len(out_paths))
    return out_paths
