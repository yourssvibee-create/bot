"""Brand-aware audio bed router.

Per the brief:
- ViralClips: speaker voice carries. Trending sound at -18dB UNDER
  speaker. Silence allowed on dramatic beats.
- GTA6Vault: SEASON-AWARE.
    * current GTA 6 action -> trending audio <48h old
    * GTAV farewell / nostalgia -> melancholic nostalgic
      (Djo "End of Beginning" style — the sound IS the mood)
    * RP / dialogue clips -> in-game dialogue carries, low ambient under
- Controversies: NO music under speech. 1-second shock frame + final
  sting only. Silence is the point.

Trending audio must be <48h old at time of upload (hijack rule).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal, Optional

from shared.logging import get_logger
from shared.virality import pick_audio

from ..brands import Brand

log = get_logger("bot6.audio.season_router")

GtaMode = Literal["current_action", "nostalgia", "rp_dialogue"]

# Decibel level to duck the bed under speaker voice. Brief: -18dB.
DUCK_DB_UNDER_SPEECH = -18
# Freshness bound for trending audio (hijack rule).
TRENDING_MAX_AGE_HOURS = 48


@dataclass(frozen=True)
class AudioPlan:
    """What the renderer should do with audio.

    - bed: dict from shared.virality.pick_audio, or None for no bed.
    - bed_db: how much to duck the bed under speech (ignored if bed is None).
    - sting_frame_sec: play a bed sting for this many seconds at frame 0
      only, then cut (Controversies). None = no sting-only mode.
    - allow_final_sting: play a short bed again over the last 1-2s (Controversies).
    - mood: free-form tag for downstream metadata.
    """
    bed: Optional[dict[str, Any]]
    bed_db: int
    sting_frame_sec: Optional[float]
    allow_final_sting: bool
    mood: str


def _trending(*, niche: str, platform: str, runtime_sec: int) -> Optional[dict[str, Any]]:
    """Trending sound <48h old, monetization-safe (bed is under speech)."""
    return pick_audio(
        platform=platform,
        niche=niche,
        max_runtime_sec=runtime_sec,
        allow_copyrighted=False,
        max_age_hours=TRENDING_MAX_AGE_HOURS,
    )


def _nostalgic(*, platform: str, runtime_sec: int) -> Optional[dict[str, Any]]:
    """Melancholic nostalgic bed for GTAV farewell content. Not trending
    freshness — the mood is the hook, not the algorithmic hijack."""
    return pick_audio(
        platform=platform,
        niche="gta6vault_nostalgia",
        max_runtime_sec=runtime_sec,
        allow_copyrighted=False,
    )


def plan(
    *,
    brand: Brand,
    platform: str,
    runtime_sec: int,
    gta_mode: Optional[GtaMode] = None,
) -> AudioPlan:
    """Return an AudioPlan the renderer can consume.

    `gta_mode` is required when brand=='gta6vault' (routed by the
    pipeline's season detector); ignored otherwise.
    """
    if brand == "controversies":
        # No music under speech. 1s opening shock frame + final sting only.
        return AudioPlan(
            bed=_trending(niche="controversies", platform=platform, runtime_sec=runtime_sec),
            bed_db=0,  # played clean on sting frames, not ducked under speech
            sting_frame_sec=1.0,
            allow_final_sting=True,
            mood="cold_open",
        )

    if brand == "viralclips":
        bed = _trending(niche="viralclips", platform=platform, runtime_sec=runtime_sec)
        return AudioPlan(
            bed=bed,
            bed_db=DUCK_DB_UNDER_SPEECH,
            sting_frame_sec=None,
            allow_final_sting=False,
            mood="podcast_trending_under",
        )

    if brand == "gta6vault":
        mode = gta_mode or "current_action"
        if mode == "nostalgia":
            return AudioPlan(
                bed=_nostalgic(platform=platform, runtime_sec=runtime_sec),
                bed_db=-6,  # nostalgia is the mood; sit closer to speech
                sting_frame_sec=None,
                allow_final_sting=False,
                mood="gta_nostalgia",
            )
        if mode == "rp_dialogue":
            # In-game dialogue carries. Low ambient bed.
            return AudioPlan(
                bed=_trending(niche="gta6vault_ambient", platform=platform, runtime_sec=runtime_sec),
                bed_db=-24,
                sting_frame_sec=None,
                allow_final_sting=False,
                mood="rp_dialogue",
            )
        # current_action — hijack trending
        return AudioPlan(
            bed=_trending(niche="gta6vault", platform=platform, runtime_sec=runtime_sec),
            bed_db=DUCK_DB_UNDER_SPEECH,
            sting_frame_sec=None,
            allow_final_sting=False,
            mood="gta_current_action",
        )

    log.warning("audio_plan_unknown_brand brand=%s", brand)
    return AudioPlan(bed=None, bed_db=0, sting_frame_sec=None, allow_final_sting=False, mood="unknown")
