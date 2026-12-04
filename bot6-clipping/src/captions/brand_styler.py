"""Per-brand caption style descriptor.

The renderer (src/render/captions.py) builds timing cues; this module
decides how they look on screen. Returns an ASS/libass style block that
the ffmpeg subtitle filter can consume, plus animation hints for the
word-pop pass.

Brands:
- ViralClips: yellow outline on black fill, bouncy centered, high contrast.
- GTA6Vault: white chunky gaming font, yellow/green highlight on key words,
  subtle screen shake on impact words (headshot/wins — applied by renderer).
- Controversies: bold red/white Q&A overlay. Question in red top-third,
  answer reveals in white bottom. Bold sans-serif, centered.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from ..brands import Brand

Position = Literal["center", "top_third", "bottom_third"]


@dataclass(frozen=True)
class CaptionStyle:
    """Everything the renderer needs to style burned-in captions."""
    font_family: str
    font_size_px: int
    primary_color_hex: str      # main fill
    outline_color_hex: str
    highlight_color_hex: str    # word-pop color on emphasized words
    outline_px: int
    position: Position
    bold: bool
    uppercase: bool
    bounce_animation: bool      # ViralClips bouncy pop
    screen_shake_on_impact: bool  # GTA6Vault impact words
    # Controversies Q&A mode: question at top_third, answer reveals bottom
    qa_dual_position: bool


_VIRALCLIPS = CaptionStyle(
    font_family="Montserrat Black",
    font_size_px=84,
    primary_color_hex="#000000",      # black fill
    outline_color_hex="#FFE700",      # yellow outline
    highlight_color_hex="#FFE700",
    outline_px=6,
    position="center",
    bold=True,
    uppercase=True,
    bounce_animation=True,
    screen_shake_on_impact=False,
    qa_dual_position=False,
)

_GTA6VAULT = CaptionStyle(
    font_family="Impact",
    font_size_px=92,
    primary_color_hex="#FFFFFF",      # white chunky
    outline_color_hex="#000000",
    highlight_color_hex="#39FF14",    # neon green highlight on key words
    outline_px=8,
    position="center",
    bold=True,
    uppercase=True,
    bounce_animation=False,
    screen_shake_on_impact=True,
    qa_dual_position=False,
)

_CONTROVERSIES = CaptionStyle(
    font_family="Montserrat Black",
    font_size_px=76,
    primary_color_hex="#FFFFFF",      # white answer
    outline_color_hex="#000000",
    highlight_color_hex="#E31B23",    # red question overlay
    outline_px=5,
    position="center",
    bold=True,
    uppercase=False,                  # questions read better mixed-case
    bounce_animation=False,
    screen_shake_on_impact=False,
    qa_dual_position=True,
)


_REGISTRY: dict[Brand, CaptionStyle] = {
    "viralclips": _VIRALCLIPS,
    "gta6vault": _GTA6VAULT,
    "controversies": _CONTROVERSIES,
}


def style_for(brand: Brand) -> CaptionStyle:
    return _REGISTRY[brand]


# ─── ASS style string builders ────────────────────────────────────────────
# libass expects colors in &HAABBGGRR& (reversed) hex. Alpha 00 = opaque.

def _ass_color(hex_rgb: str) -> str:
    h = hex_rgb.lstrip("#")
    if len(h) != 6:
        h = "FFFFFF"
    r, g, b = h[0:2], h[2:4], h[4:6]
    return f"&H00{b}{g}{r}&"


def to_ass_style(style: CaptionStyle, *, name: str = "BotSix") -> str:
    """ASS v4+ Style line the subtitles filter consumes."""
    primary = _ass_color(style.primary_color_hex)
    outline = _ass_color(style.outline_color_hex)
    alignment = {"center": 5, "top_third": 8, "bottom_third": 2}[style.position]
    bold = -1 if style.bold else 0
    return (
        f"Style: {name},{style.font_family},{style.font_size_px},"
        f"{primary},{primary},{outline},&H00000000&,"
        f"{bold},0,0,0,100,100,0,0,1,{style.outline_px},0,"
        f"{alignment},40,40,80,1"
    )
