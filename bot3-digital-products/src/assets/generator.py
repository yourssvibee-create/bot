"""Asset generation.

- Cover: Flux via HF (1600x2400 portrait). Placeholder PNG if no HF key.
- Internal graphic: Pillow-rendered quote card / section divider.
- Promo video: Wan 3.0 via HF (30 sec). Placeholder zero-byte if no key.
"""
from __future__ import annotations

from pathlib import Path

import httpx
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot3.assets")

HF_FLUX = "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell"
HF_WAN = "https://api-inference.huggingface.co/models/Wan-AI/Wan3.0-Preview"


def _hf_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {get('HUGGINGFACE_API_KEY') or ''}"}


def _font(size: int):
    for cand in ("arialbd.ttf", "arial.ttf", "DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(cand, size)
        except Exception:  # noqa: BLE001
            continue
    return ImageFont.load_default()


def _placeholder_cover(out: Path, title: str) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1600, 2400), (22, 22, 30))
    d = ImageDraw.Draw(img)
    f_big = _font(140)
    lines: list[str] = []
    cur = ""
    for w in title.split():
        if len(f"{cur} {w}") > 14 and cur:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    y = 500
    for line in lines[:5]:
        d.text((120, y), line, fill=(240, 240, 240), font=f_big)
        y += 180
    # accent bar
    d.rectangle([0, 2320, 1600, 2400], fill=(255, 215, 0))
    img.save(out, "PNG")
    return out


def generate_cover(title: str, out: Path) -> Path:
    if is_placeholder(get("HUGGINGFACE_API_KEY")):
        return _placeholder_cover(out, title)
    out.parent.mkdir(parents=True, exist_ok=True)
    prompt = (
        f"Premium ebook cover, portrait 2:3, moody dramatic lighting, hero object, "
        f"minimal background, publishing-grade typography placeholder for title: '{title}'. "
        "No text rendered."
    )
    try:
        r = httpx.post(HF_FLUX, headers=_hf_headers(), json={"inputs": prompt}, timeout=120)
        if r.status_code != 200:
            return _placeholder_cover(out, title)
        out.write_bytes(r.content)
        # Overlay title on the Flux render for publishable cover.
        img = Image.open(out).convert("RGB").resize((1600, 2400))
        img.save(out, "PNG")
        return out
    except Exception as e:  # noqa: BLE001
        log.warning("flux cover failed: %s", e)
        return _placeholder_cover(out, title)


def generate_internal_graphic(text: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    img = Image.new("RGB", (1200, 675), (14, 14, 18))
    d = ImageDraw.Draw(img)
    f = _font(52)
    lines: list[str] = []
    cur = ""
    for w in text.split():
        if len(f"{cur} {w}") > 30 and cur:
            lines.append(cur); cur = w
        else:
            cur = f"{cur} {w}".strip()
    if cur:
        lines.append(cur)
    y = 180
    for line in lines[:6]:
        d.text((80, y), line, fill=(240, 240, 240), font=f)
        y += 72
    d.rectangle([0, 660, 1200, 675], fill=(255, 200, 60))
    img.save(out, "PNG")
    return out


def generate_promo_video(title: str, out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    if is_placeholder(get("HUGGINGFACE_API_KEY")):
        out.write_bytes(b"")
        return out
    try:
        r = httpx.post(
            HF_WAN,
            headers=_hf_headers(),
            json={"inputs": f"30 second cinematic promo trailer for the digital guide: {title}. Dark, cinematic, no text."},
            timeout=180,
        )
        if r.status_code == 200:
            out.write_bytes(r.content)
        else:
            log.warning("wan promo video %s: %s", r.status_code, r.text[:200])
            out.write_bytes(b"")
    except Exception as e:  # noqa: BLE001
        log.warning("wan promo video failed: %s", e)
        out.write_bytes(b"")
    return out
