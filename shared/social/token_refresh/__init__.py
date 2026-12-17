"""Per-platform token refresh entry points used by the nightly health job.

Each module exposes a `refresh(bot_id: str) -> dict` function. Headless
login fallbacks (Patchright) live here too so they stay out of the hot
posting path.
"""
from . import (
    tiktok_refresh, meta_refresh, pinterest_refresh,
    linkedin_refresh, youtube_refresh, x_refresh, reddit_refresh,
)

REFRESHERS = {
    "tiktok": tiktok_refresh.refresh,
    "meta": meta_refresh.refresh,
    "pinterest": pinterest_refresh.refresh,
    "linkedin": linkedin_refresh.refresh,
    "youtube": youtube_refresh.refresh,
    "x": x_refresh.refresh,
    "reddit": reddit_refresh.refresh,
}
