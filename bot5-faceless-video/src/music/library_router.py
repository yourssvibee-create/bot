"""Per-niche music source routing.

Hard rules (from the brief):

  * Mysteries long-form : dark cinematic drone / piano. NEVER trending audio
    on long-form (copyright-strike risk kills the AdSense channel).
    Shorts may use ambient trending if the source flags it commercial-safe.
  * Stoicism (any length) : soft marble / orchestral ambient. NEVER trending.
  * Wealth long-form      : luxury ambient (deep bass, slow piano).
                            Hard-cut to silence on stat-lands (pattern break).
  * Wealth shorts         : trending audio WHERE commercially safe.

A `pick_music()` call returns a `MusicPick` or raises if the requested
source would violate the long-form rule. Downstream renderers mix at
-18 dB under voiceover (universal rule).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from src.niches import NICHES, Niche

Format = Literal["short", "longform"]
Source = Literal["self_licensed", "pixabay", "trending_commercial_safe", "edge_tts_library"]


@dataclass(frozen=True)
class MusicLibrary:
    niche: Niche
    long_form_sources: tuple[Source, ...]   # allowed sources for long-form
    short_sources: tuple[Source, ...]       # allowed sources for shorts
    mood: str                               # human-readable mood tag
    mix_db_under_voice: float = -18.0
    allow_silence_cut: bool = False         # wealth only: hard-cut to silence


_MYSTERIES = MusicLibrary(
    niche="mysteries",
    long_form_sources=("self_licensed", "pixabay", "edge_tts_library"),
    short_sources=("self_licensed", "pixabay", "trending_commercial_safe",
                   "edge_tts_library"),
    mood="dark_cinematic_drone_or_piano",
)

_STOICISM = MusicLibrary(
    niche="stoicism",
    long_form_sources=("self_licensed", "pixabay", "edge_tts_library"),
    short_sources=("self_licensed", "pixabay", "edge_tts_library"),  # no trending; wrong tone
    mood="soft_marble_orchestral",
)

_WEALTH = MusicLibrary(
    niche="wealth",
    long_form_sources=("self_licensed", "pixabay", "edge_tts_library"),
    short_sources=("self_licensed", "pixabay", "trending_commercial_safe",
                   "edge_tts_library"),
    mood="luxury_ambient_deep_bass",
    allow_silence_cut=True,
)


MUSIC_LIBRARIES: dict[Niche, MusicLibrary] = {
    "mysteries": _MYSTERIES,
    "stoicism":  _STOICISM,
    "wealth":    _WEALTH,
}


@dataclass(frozen=True)
class MusicPick:
    niche: Niche
    fmt: Format
    source: Source
    mood: str
    mix_db: float
    silence_cut_on_stat_lands: bool


class MusicRuleError(ValueError):
    """Raised when the requested source isn't allowed for this niche+format."""


def pick_music(niche: Niche, fmt: Format, source: Source) -> MusicPick:
    if niche not in NICHES:
        raise MusicRuleError(f"unknown niche: {niche}")
    lib = MUSIC_LIBRARIES[niche]
    allowed = lib.long_form_sources if fmt == "longform" else lib.short_sources
    if source not in allowed:
        raise MusicRuleError(
            f"source {source!r} not allowed for {niche} {fmt} "
            f"(allowed: {', '.join(allowed)})"
        )
    return MusicPick(
        niche=niche,
        fmt=fmt,
        source=source,
        mood=lib.mood,
        mix_db=lib.mix_db_under_voice,
        silence_cut_on_stat_lands=(lib.allow_silence_cut and fmt == "longform"
                                   and niche == "wealth"),
    )


__all__ = ["MUSIC_LIBRARIES", "MusicLibrary", "MusicPick", "MusicRuleError", "pick_music"]
