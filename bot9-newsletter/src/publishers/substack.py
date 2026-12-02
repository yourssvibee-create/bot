"""Substack publisher — Playwright flow (no public write API).

Uses the editor's "canonical URL" field in post settings.
"""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_substack_session


class SubstackPublisher(Publisher):
    name = "substack"
    fmt = "md"

    def is_configured(self) -> bool:
        return has_substack_session()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("substack playwright flow")
