"""Beehiiv primary newsletter publisher — API wiring deferred."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_beehiiv


class BeehiivPublisher(Publisher):
    name = "beehiiv"
    fmt = "md"
    requires_live = True

    def is_configured(self) -> bool:
        return has_beehiiv()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        # TODO: POST /publications/{pub_id}/posts with canonical_url in `custom_canonical_url`.
        raise NotImplementedError("beehiiv POST /posts")
