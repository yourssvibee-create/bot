"""Notion publisher — public page in a dedicated DB, canonical in a URL property."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_notion


class NotionPublisher(Publisher):
    name = "notion"
    fmt = "md"

    def is_configured(self) -> bool:
        return has_notion()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("notion POST /v1/pages")
