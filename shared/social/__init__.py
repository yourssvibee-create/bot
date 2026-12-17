"""Shared social-media pool.

Entry points:
    from shared.social import tiktok, meta, pinterest, linkedin, youtube, x, reddit
    tiktok.post(bot_id="bot2", video_url=..., caption=...)

App-level secrets (CLIENT_ID/SECRET, APP_ID/SECRET) live in /.env.pool.
Per-account tokens live in each bot's /botN/.env.
"""
from .providers import tiktok, meta, pinterest, linkedin, youtube, x, reddit

__all__ = ["tiktok", "meta", "pinterest", "linkedin", "youtube", "x", "reddit"]
