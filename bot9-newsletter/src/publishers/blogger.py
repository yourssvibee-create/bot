"""Blogger publisher — canonical lives in the post HTML `<head>` injection."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_blogger


class BloggerPublisher(Publisher):
    name = "blogger"
    fmt = "html"

    def is_configured(self) -> bool:
        return has_blogger()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("blogger v3 /blogs/{id}/posts")
