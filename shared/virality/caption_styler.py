"""Per-niche burn-in caption spec.

92% of social video is watched muted — captions are a requirement, not an
extra. Every bot renders captions client-side (ffmpeg/drawtext or a
remotion/renderer pipeline); this module tells the renderer *what the
captions should look like* for a given niche.

The spec is intentionally renderer-agnostic: fields map 1:1 to drawtext,
Pillow, or Remotion props. Each renderer has its own adapter that
translates CaptionStyle → the parameters its library needs.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(frozen=True)
class CaptionStyle:
    niche: str
    font_family: str
    font_size_px: int
    primary_color: str          # hex, text fill
    outline_color: str          # hex, stroke
    outline_px: int
    highlight_color: str        # hex, word-by-word active-word fill
    background: str             # "none" | "box" | "gradient"
    alignment: str              # "center" | "left" | "right"
    position: str               # "top" | "middle" | "bottom" | "safe-bottom"
    animation: str              # "word_highlight" | "typewriter" | "bounce" | "pop"
    words_per_group: int        # how many words appear at once
    emoji_accents: bool
    uppercase: bool
    extras: dict[str, Any] = field(default_factory=dict)

    def to_renderer_dict(self) -> dict[str, Any]:
        return asdict(self)


# Niche presets. These are the ground-truth values that bots 5/6/16
# reference by name — never hand-edit them inside a bot.
NICHE_STYLES: dict[str, CaptionStyle] = {
    "mysteries": CaptionStyle(
        niche="mysteries",
        font_family="Cinzel Serif",
        font_size_px=72,
        primary_color="#FFFFFF",
        outline_color="#8B0000",
        outline_px=4,
        highlight_color="#B22222",
        background="none",
        alignment="center",
        position="middle",
        animation="word_highlight",
        words_per_group=3,
        emoji_accents=False,
        uppercase=False,
    ),
    "stoicism": CaptionStyle(
        niche="stoicism",
        font_family="Trajan Pro",
        font_size_px=64,
        primary_color="#F8F4E3",
        outline_color="#B8860B",
        outline_px=3,
        highlight_color="#DAA520",
        background="none",
        alignment="center",
        position="middle",
        animation="word_highlight",
        words_per_group=3,
        emoji_accents=False,
        uppercase=True,
    ),
    "wealth": CaptionStyle(
        niche="wealth",
        font_family="Montserrat Black",
        font_size_px=80,
        primary_color="#00FF66",
        outline_color="#000000",
        outline_px=5,
        highlight_color="#FFFFFF",
        background="none",
        alignment="left",
        position="middle",
        animation="word_highlight",
        words_per_group=4,
        emoji_accents=True,
        uppercase=False,
    ),
    "viralclips": CaptionStyle(
        niche="viralclips",
        font_family="Komika Axis",
        font_size_px=72,
        primary_color="#FFEE00",
        outline_color="#000000",
        outline_px=5,
        highlight_color="#FFFFFF",
        background="none",
        alignment="center",
        position="safe-bottom",
        animation="bounce",
        words_per_group=3,
        emoji_accents=False,
        uppercase=True,
    ),
    "gta6vault": CaptionStyle(
        niche="gta6vault",
        font_family="Pricedown",
        font_size_px=76,
        primary_color="#FFFFFF",
        outline_color="#000000",
        outline_px=6,
        highlight_color="#FF66CC",
        background="none",
        alignment="center",
        position="safe-bottom",
        animation="pop",
        words_per_group=3,
        emoji_accents=False,
        uppercase=True,
    ),
    "controversies": CaptionStyle(
        niche="controversies",
        font_family="Impact",
        font_size_px=80,
        primary_color="#FFFFFF",
        outline_color="#CC0000",
        outline_px=5,
        highlight_color="#FF0000",
        background="box",
        alignment="center",
        position="middle",
        animation="word_highlight",
        words_per_group=4,
        emoji_accents=False,
        uppercase=True,
    ),
    "tts_affiliate": CaptionStyle(
        niche="tts_affiliate",
        font_family="Montserrat Black",
        font_size_px=84,
        primary_color="#FFFFFF",
        outline_color="#000000",
        outline_px=6,
        highlight_color="#00E5FF",
        background="none",
        alignment="center",
        position="safe-bottom",
        animation="pop",
        words_per_group=3,
        emoji_accents=True,
        uppercase=False,
    ),
}


def style_captions(niche: str) -> CaptionStyle:
    """Look up the caption style for a niche. Unknown niche → wealth default
    (bold, high-contrast, universally legible)."""
    return NICHE_STYLES.get(niche.lower(), NICHE_STYLES["wealth"])
