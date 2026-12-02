"""WordPress.com publisher — rel=canonical via Yoast meta or the `canonical_url` post field."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_wordpress


class WordPressPublisher(Publisher):
    name = "wordpress"
    fmt = "html"

    def is_configured(self) -> bool:
        return has_wordpress()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("wordpress.com /sites/{site}/posts/new")
