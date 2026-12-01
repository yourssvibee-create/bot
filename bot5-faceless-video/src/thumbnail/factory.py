"""Thumbnail factory — generate N candidate 1280x720 PNGs per script.

CTR rotation: after the first 48h post-upload, poll CTR per candidate
thumbnail and swap to the leader. Shorts don't use thumbnails (YT ignores
them for vertical) so this is long-form only.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont  # noqa: F401

from shared.logging import get_logger

log = get_logger("bot5.thumbnail")

W, H = 1280, 720

_VARIANTS = [
    {"bg": (18, 18, 24), "accent": (255, 215, 0), "layout": "left"},
    {"bg": (24, 16, 32), "accent": (255, 80, 110), "layout": "center"},
    {"bg": (12, 28, 36), "accent": (80, 220, 255), "layout": "right"},
]


_BUNDLED_FONTS_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"


def _font(size: int):
    for ttf in sorted(_BUNDLED_FONTS_DIR.glob("*-Bold.ttf")) + sorted(_BUNDLED_FONTS_DIR.glob("*.ttf")):
        try:
            return ImageFont.truetype(str(ttf), size)
        except Exception:  # noqa: BLE001
            continue
    for cand in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(cand, size)
        except Exception:  # noqa: BLE001
            continue
    return ImageFont.load_default()


def _render_one(title: str, variant: dict, out: Path) -> Path:
    img = Image.new("RGB", (W, H), variant["bg"])
    d = ImageDraw.Draw(img)
    # subtle noise/grad
    overlay = Image.new("RGB", (W, H), variant["bg"]).filter(ImageFilter.GaussianBlur(40))
    img = Image.blend(img, overlay, 0.3)
    d = ImageDraw.Draw(img)

    f = _font(92)
    lines: list[str] = []
    cur = ""
    for w in title.split():
        trial = f"{cur} {w}".strip()
        if len(trial) > 18 and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)

    y0 = 160
    line_h = 110
    if variant["layout"] == "center":
        for i, line in enumerate(lines[:4]):
            bb = d.textbbox((0, 0), line, font=f)
            tw = bb[2] - bb[0]
            d.text(((W - tw) / 2, y0 + i * line_h), line, fill=(240, 240, 240), font=f)
    else:
        x0 = 80 if variant["layout"] == "left" else 640
        for i, line in enumerate(lines[:4]):
            d.text((x0, y0 + i * line_h), line, fill=(240, 240, 240), font=f)

    # Accent bar
    d.rectangle([0, H - 20, W, H], fill=variant["accent"])
    img.save(out, "PNG")
    return out


def make_thumbnail(title: str, out_dir: Path, n: int = 3) -> list[Path]:
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []
    for i, variant in enumerate(_VARIANTS[:n]):
        p = out_dir / f"thumb_{i}.png"
        _render_one(title, variant, p)
        paths.append(p)
    log.info("thumbnails: %d variants -> %s", len(paths), out_dir)
    return paths


@dataclass
class ThumbScore:
    path: Path
    ctr_pct: float


def pick_best_by_ctr(scores: list[ThumbScore]) -> ThumbScore | None:
    """Return the highest-CTR thumbnail; None if the list is empty."""
    if not scores:
        return None
    return max(scores, key=lambda s: s.ctr_pct)
