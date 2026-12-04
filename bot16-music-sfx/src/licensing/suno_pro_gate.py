"""Licensing gate for marketplace uploads.

User decision 2026-12-04: FREE path only — Stable Audio Open for commercial
resale, AudioJungle disabled by default. The gate stays in place so a future
Suno Pro upgrade just flips BOT16_SUNO_LICENSE=PRO and enables AudioJungle.

Rules:
  * AudioJungle requires `BOT16_SUNO_LICENSE == 'PRO'` AND track source
    `suno`. Anything else → hard-reject.
  * Stable Audio Open → licensed for commercial resale, allowed everywhere.
  * Suno without Pro → Bandcamp / Gumroad only (personal + permissive terms).
"""
from __future__ import annotations

from dataclasses import dataclass

from shared.config import get
from shared.logging import get_logger

log = get_logger("bot16.licensing")

MARKETPLACES = ("audiojungle", "pond5", "bandcamp", "gumroad")


@dataclass(frozen=True)
class LicensingDecision:
    marketplace: str
    allowed: bool
    reason: str


def _is_pro() -> bool:
    return (get("BOT16_SUNO_LICENSE") or "FREE").strip().upper() == "PRO"


def decide(*, marketplace: str, source: str) -> LicensingDecision:
    """source ∈ {'suno','stable_audio','edge_tts'}"""
    marketplace = marketplace.lower()
    source = source.lower()
    if marketplace == "audiojungle":
        if source == "suno" and _is_pro():
            return LicensingDecision(marketplace, True, "suno_pro")
        if source == "stable_audio":
            return LicensingDecision(marketplace, True, "stable_audio_open")
        return LicensingDecision(marketplace, False,
                                 "AudioJungle requires Suno Pro or Stable Audio source")
    if marketplace in ("pond5", "bandcamp", "gumroad"):
        if source in ("stable_audio", "suno", "edge_tts"):
            return LicensingDecision(marketplace, True, "ok")
    return LicensingDecision(marketplace, False, "unknown marketplace")


def filter_marketplaces(source: str, marketplaces: list[str] | None = None) -> list[str]:
    targets = marketplaces or list(MARKETPLACES)
    out = []
    for m in targets:
        d = decide(marketplace=m, source=source)
        if d.allowed:
            out.append(m)
        else:
            log.info("reject_marketplace", extra={"m": m, "reason": d.reason})
    return out


__all__ = ["MARKETPLACES", "LicensingDecision", "decide", "filter_marketplaces"]
