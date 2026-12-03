"""Shared virality toolkit — called by every social bot before publish.

Public surface (what bots import):

    from shared.virality import (
        pick_audio,           # returns a shared_trending_audio row for a video
        style_captions,       # burn-in caption spec for a niche
        generate_hooks,       # 5-7 hook variants via LLM
        title_description,    # platform-specific title + description + tags
        score_video,          # LLM 0-100 virality score; reject <70
    )

Hourly audio refresh is a worker: `python -m shared.virality.trending_audio_fetcher`.
"""
from .caption_styler import NICHE_STYLES, style_captions
from .hook_generator import generate_hooks
from .title_descriptor import title_description
from .trending_audio_fetcher import pick_audio, refresh_trending_audio
from .virality_scorer import SCORE_REJECT_BELOW, score_video

__all__ = [
    "NICHE_STYLES",
    "SCORE_REJECT_BELOW",
    "generate_hooks",
    "pick_audio",
    "refresh_trending_audio",
    "score_video",
    "style_captions",
    "title_description",
]
