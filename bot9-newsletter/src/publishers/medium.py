"""Medium publisher — passes `canonicalUrl` in the POST /users/{id}/posts body."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_medium


class MediumPublisher(Publisher):
    name = "medium"
    fmt = "md"

    def is_configured(self) -> bool:
        return has_medium()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("medium POST /users/{id}/posts")
