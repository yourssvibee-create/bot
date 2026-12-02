"""Publisher base: enforces the canonical/bio/inline-link gate uniformly
and the BOT9_PUBLISH_LIVE kill-switch.

Every publisher inherits from `Publisher` and implements `_do_publish`.
The base's `publish()` is the only external entrypoint — it runs the
enforcer FIRST, records `canonical_set`/`bio_included`/`inline_link_count`,
then only calls the subclass if `publish_live()` is true.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

from shared.logging import get_logger

from src.config import publish_live
from src.enforce import apply as _enforce_apply

log = get_logger("bot9.publishers")


@dataclass
class PublishResult:
    platform: str
    ok: bool
    platform_url: str | None = None
    platform_post_id: str | None = None
    canonical_set: bool = False
    bio_included: bool = False
    inline_link_count: int = 0
    error: str | None = None
    dry_run: bool = False
    extra: dict = field(default_factory=dict)


class Publisher:
    """Base class. Subclass + implement `_do_publish`."""

    name: str = ""
    fmt: Literal["md", "html"] = "md"
    requires_live: bool = True  # if false (e.g. blog publisher) still runs in dry mode

    # Override per subclass to short-circuit when a token is absent.
    def is_configured(self) -> bool:
        return True

    def publish(self, *, edition: dict, body_md: str) -> PublishResult:
        slug = edition["slug"]
        # ---- Enforcement gate (always runs, even in dry mode) ----
        try:
            payload = _enforce_apply(body_md, slug=slug, fmt=self.fmt)
        except Exception as e:
            log.exception("bot9.enforce_failed", extra={"platform": self.name})
            return PublishResult(
                platform=self.name, ok=False, error=f"enforce:{e}",
            )

        # ---- Kill-switch gate ----
        if self.requires_live and not publish_live():
            log.info(
                "bot9.publisher.dry_run",
                extra={"platform": self.name, "slug": slug, "canonical": payload.canonical_url},
            )
            return PublishResult(
                platform=self.name,
                ok=True,
                dry_run=True,
                canonical_set=True,
                bio_included=payload.bio_included,
                inline_link_count=payload.inline_link_count,
            )

        if not self.is_configured():
            return PublishResult(
                platform=self.name, ok=False, error="credentials_missing",
            )

        # ---- Real dispatch ----
        try:
            r = self._do_publish(edition=edition, body=payload.body, canonical_url=payload.canonical_url)
            r.canonical_set = True
            r.bio_included = payload.bio_included
            r.inline_link_count = payload.inline_link_count
            return r
        except NotImplementedError as e:
            return PublishResult(platform=self.name, ok=False, error=f"not_implemented:{e}")
        except Exception as e:
            log.exception("bot9.publisher.failed", extra={"platform": self.name})
            return PublishResult(platform=self.name, ok=False, error=str(e))

    # ---- Subclass contract ----
    def _do_publish(self, *, edition: dict, body: str, canonical_url: str) -> PublishResult:
        raise NotImplementedError(f"{self.name} API wiring not yet implemented")
