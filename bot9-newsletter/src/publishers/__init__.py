"""Publisher registry.

Every publisher implements `publish(edition, variant) -> PublishResult`.
Only Beehiiv + blog are "primary"; the 10 republish platforms run through
`REPUBLISH_PLATFORMS`.

API wiring is deferred — these are stubs that raise `NotImplementedError`
unless `BOT9_PUBLISH_LIVE=true` is explicitly set AND a token for that
platform is present. Enforcer runs in the stubs so the compliance contract
is exercised even in dry-run.
"""
from __future__ import annotations

from ._base import PublishResult, Publisher

from . import beehiiv, blog
from . import medium, wordpress, blogger, devto, hashnode, notion, tumblr, mirror
from . import linkedin_articles, substack


PRIMARY: dict[str, Publisher] = {
    "beehiiv": beehiiv.BeehiivPublisher(),
    "blog":    blog.BlogPublisher(),
}

REPUBLISH: dict[str, Publisher] = {
    "medium":            medium.MediumPublisher(),
    "wordpress":         wordpress.WordPressPublisher(),
    "blogger":           blogger.BloggerPublisher(),
    "devto":             devto.DevtoPublisher(),
    "hashnode":          hashnode.HashnodePublisher(),
    "notion":            notion.NotionPublisher(),
    "tumblr":            tumblr.TumblrPublisher(),
    "mirror":            mirror.MirrorPublisher(),
    "linkedin_articles": linkedin_articles.LinkedInArticlesPublisher(),
    "substack":          substack.SubstackPublisher(),
}

REPUBLISH_PLATFORMS = tuple(REPUBLISH.keys())

__all__ = ["PRIMARY", "REPUBLISH", "REPUBLISH_PLATFORMS", "PublishResult", "Publisher"]
