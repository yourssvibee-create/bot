"""Mirror.xyz publisher — wallet-linked, canonical in the entry metadata."""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_mirror


class MirrorPublisher(Publisher):
    name = "mirror"
    fmt = "md"

    def is_configured(self) -> bool:
        return has_mirror()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("mirror.xyz entries API")
