"""blog.ominvo.com publisher: git-commit the markdown into the Next.js repo,
Vercel auto-deploys.

The blog self-canonicalizes to ominvo.com/<slug> (the Beehiiv-first canonical
strategy). API wiring deferred — subclass raises NotImplementedError until
the Next.js blog repo path + GitHub write flow is wired through BOT11_VERCEL_TOKEN.
"""
from __future__ import annotations

from ._base import Publisher, PublishResult


class BlogPublisher(Publisher):
    name = "blog"
    fmt = "md"
    requires_live = True

    def _do_publish(self, *, edition, body, canonical_url) -> PublishResult:
        # TODO: git commit `content/newsletters/<slug>.md` → push → Vercel build hook.
        raise NotImplementedError("blog: git commit → vercel")
