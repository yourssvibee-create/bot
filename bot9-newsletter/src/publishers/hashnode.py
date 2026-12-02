"""Hashnode publisher — GraphQL createPublicationStory with `originalArticleURL`."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_hashnode


class HashnodePublisher(Publisher):
    name = "hashnode"
    fmt = "md"

    def is_configured(self) -> bool:
        return has_hashnode()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("hashnode GraphQL createPublicationStory")
