"""Tumblr publisher — v2/blog/{blog}/post with html body including <link rel=canonical>."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_tumblr


class TumblrPublisher(Publisher):
    name = "tumblr"
    fmt = "html"

    def is_configured(self) -> bool:
        return has_tumblr()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("tumblr v2 /blog/{blog}/post")
