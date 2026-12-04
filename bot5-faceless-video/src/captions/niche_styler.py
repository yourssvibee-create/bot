"""Per-niche caption style — font, color, alignment, highlight behavior.

Used by the render pipeline when burning captions into the final frame.
92% watch muted, so captions are mandatory on every video; this module
controls how they look so each brand reads as its own channel from the
first frame.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from src.niches import NICHES, Niche

Align = Literal["center", "left", "right"]
HighlightMode = Literal["word_by_word", "line", "none"]


@dataclass(frozen=True)
class CaptionStyle:
    niche: Niche
    font_family: str             # font-family string the renderer resolves to a file
    font_weight: Literal["regular", "bold", "black"]
    primary_color: str           # hex, caption fill
    background_color: str        # hex, letterbox / underlay
    highlight_color: str         # hex, applied to the live word/line
    alignment: Align
    highlight_mode: HighlightMode
    letter_spacing_em: float     # extra tracking; 0.0 = default
    max_chars_per_line: int
    uppercase: bool
    emoji_accents: tuple[str, ...]   # allowed emojis (empty = none); hard cap of ONE per video


_MYSTERIES = CaptionStyle(
    niche="mysteries",
    font_family="Playfair Display",      # eerie serif
    font_weight="bold",
    primary_color="#FFFFFF",
    background_color="#000000",
    highlight_color="#B10000",           # deep red
    alignment="center",
    highlight_mode="word_by_word",
    letter_spacing_em=0.0,
    max_chars_per_line=28,
    uppercase=False,
    emoji_accents=(),
)

_STOICISM = CaptionStyle(
    niche="stoicism",
    font_family="Cinzel",                # marble / Trajan feel
    font_weight="regular",
    primary_color="#E8D9A8",             # warm gold
    background_color="#111111",
    highlight_color="#F4E6B8",           # brighter gold
    alignment="center",
    highlight_mode="line",
    letter_spacing_em=0.08,              # wider tracking = premium
    max_chars_per_line=26,
    uppercase=True,
    emoji_accents=(),
)

_WEALTH = CaptionStyle(
    niche="wealth",
    font_family="Inter",                 # clean sans, direct read
    font_weight="black",
    primary_color="#00FF88",             # green
    background_color="#000000",
    highlight_color="#FFFFFF",           # white flash on stat lands
    alignment="left",
    highlight_mode="word_by_word",
    letter_spacing_em=0.0,
    max_chars_per_line=34,
    uppercase=False,
    emoji_accents=("💰", "📈", "⚠️"),     # one per video, sparingly
)


CAPTION_STYLES: dict[Niche, CaptionStyle] = {
    "mysteries": _MYSTERIES,
    "stoicism":  _STOICISM,
    "wealth":    _WEALTH,
}


def style_for(niche: Niche) -> CaptionStyle:
    if niche not in NICHES:
        raise ValueError(f"unknown niche: {niche}")
    return CAPTION_STYLES[niche]


__all__ = ["CAPTION_STYLES", "CaptionStyle", "style_for"]
