"""Provider singletons — call .post(bot_id=..., **kwargs)."""
from .tiktok import TikTok
from .meta import Meta
from .pinterest import Pinterest
from .linkedin import LinkedIn
from .youtube import YouTube
from .x import X
from .reddit import Reddit

tiktok = TikTok()
meta = Meta()
pinterest = Pinterest()
linkedin = LinkedIn()
youtube = YouTube()
x = X()
reddit = Reddit()

__all__ = ["tiktok", "meta", "pinterest", "linkedin", "youtube", "x", "reddit"]
