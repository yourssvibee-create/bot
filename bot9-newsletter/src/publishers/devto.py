"""Dev.to publisher — `canonical_url` frontmatter field."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_devto


class DevtoPublisher(Publisher):
    name = "devto"
    fmt = "md"

    def is_configured(self) -> bool:
        return has_devto()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("dev.to POST /articles")
