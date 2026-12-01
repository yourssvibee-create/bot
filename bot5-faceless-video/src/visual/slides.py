"""Generate per-beat slide images + SRT caption files.

Short pipeline: one portrait slide per beat (1080x1920). Caption text
is burned via ffmpeg's subtitles filter in the render step; here we only
emit the SRT.
"""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from shared.logging import get_logger

log = get_logger("bot5.visual.slides")

DEFAULT_SIZE = (1080, 1920)
BG_DARK = (14, 14, 18)
FG_WHITE = (240, 240, 240)
ACCENT = (255, 200, 60)


_BUNDLED_FONTS_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"


def _font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    # Prefer bundled fonts so GHA runners match local renders exactly.
    for ttf in sorted(_BUNDLED_FONTS_DIR.glob("*-Bold.ttf")) + sorted(_BUNDLED_FONTS_DIR.glob("*.ttf")):
        try:
            return ImageFont.truetype(str(ttf), size)
        except Exception:  # noqa: BLE001
            continue
    for candidate in ("arial.ttf", "DejaVuSans-Bold.ttf", "Arial Unicode.ttf"):
        try:
            return ImageFont.truetype(candidate, size)
        except Exception:  # noqa: BLE001
            continue
    return ImageFont.load_default()


def _wrap(text: str, max_chars: int = 22) -> list[str]:
    words = text.split()
    lines: list[str] = []
    cur = ""
    for w in words:
        trial = f"{cur} {w}".strip()
        if len(trial) > max_chars and cur:
            lines.append(cur)
            cur = w
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def make_beat_slide(beat_name: str, text: str, out: Path, size: tuple[int, int] = DEFAULT_SIZE) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    w, h = size
    img = Image.new("RGB", size, BG_DARK)
    d = ImageDraw.Draw(img)

    # Beat badge top-left
    badge_font = _font(48)
    d.text((80, 80), beat_name.upper(), fill=ACCENT, font=badge_font)

    # Main text centered
    main_font = _font(84)
    lines = _wrap(text, max_chars=22)
    line_h = 110
    total_h = line_h * len(lines)
    y = (h - total_h) // 2
    for line in lines:
        bbox = d.textbbox((0, 0), line, font=main_font)
        tw = bbox[2] - bbox[0]
        d.text(((w - tw) // 2, y), line, fill=FG_WHITE, font=main_font)
        y += line_h

    img.save(out, "PNG")
    return out


def _fmt_srt_time(sec: float) -> str:
    ms = int((sec - int(sec)) * 1000)
    h, rem = divmod(int(sec), 3600)
    m, s = divmod(rem, 60)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def burn_caption_srt(beats: list[dict], out: Path) -> Path:
    """Write an SRT whose per-beat timing matches `seconds` sums in order."""
    out.parent.mkdir(parents=True, exist_ok=True)
    t = 0.0
    with out.open("w", encoding="utf-8") as fh:
        for i, b in enumerate(beats, 1):
            start = t
            end = t + float(b["seconds"])
            fh.write(f"{i}\n{_fmt_srt_time(start)} --> {_fmt_srt_time(end)}\n{b['text']}\n\n")
            t = end
    log.info("srt: %d cues, %.1fs total -> %s", len(beats), t, out)
    return out
