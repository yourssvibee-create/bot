"""LinkedIn Articles publisher — Playwright flow (no public API).

Will reuse `shared.resilience.session_store` for the encrypted cookie jar and
`shared.playwright_base` for the stealth browser. Canonical goes into the
article's metadata via the new-article editor's "original source" field.
"""
from __future__ import annotations

from ._base import Publisher, PublishResult
from src.config import has_linkedin_session


class LinkedInArticlesPublisher(Publisher):
    name = "linkedin_articles"
    fmt = "md"
    # Voice pack v2: LinkedIn Articles publishes under the Dave Fieldston
    # persona (not the Ominvo company page). The Playwright flow must use
    # the Dave Fieldston session cookies, not any Ominvo-page admin cookies.
    author_persona = "dave_fieldston"

    def is_configured(self) -> bool:
        return has_linkedin_session()

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        raise NotImplementedError("linkedin articles playwright flow")
