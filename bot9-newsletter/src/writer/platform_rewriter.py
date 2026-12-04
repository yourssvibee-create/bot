"""Per-platform rewriter.

The same source newsletter is adapted per destination:
- Medium: longer intro, add TL;DR box, keep 1500–2000 words
- Dev.to: more technical framing, add a short code or CLI snippet if relevant
- Hashnode: dev-focused, similar to Dev.to but with more H3 scaffolding
- WordPress.com / Blogger: SEO-tuned, add meta description-length lead
- Notion: trim boilerplate, keep headings
- Tumblr: more casual, cut ~30% length
- Mirror.xyz: essay-like, no bullets if possible
- LinkedIn Articles: 1200 words, lead with a personal observation
- Substack: newsletter-native, keep conversational voice from the source
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from shared.logging import get_logger

try:
    from shared import groq_client as _groq
except Exception:  # pragma: no cover
    _groq = None  # type: ignore

log = get_logger("bot9.rewriter")

Platform = Literal[
    "medium", "wordpress", "blogger", "devto", "hashnode",
    "notion", "tumblr", "mirror", "linkedin_articles", "substack",
]

_PLATFORM_HINTS: dict[str, str] = {
    "medium":            "Add a TL;DR callout at the top. Lengthen to ~1700w. Use 3–4 H2s. Keep clap-friendly formatting (short paragraphs).",
    "wordpress":         "Add a 155-char meta-description-style lead paragraph. Keep H2 structure. ~1500w.",
    "blogger":           "Blogger-friendly HTML-safe markdown. Slightly more informal. ~1400w.",
    "devto":             "Technical framing. Add a short bash or sql snippet if contextual. Use #hashtags at the bottom. ~1500w.",
    "hashnode":          "Dev audience. More H3 scaffolding. Add a 'Takeaways' section at the end. ~1500w.",
    "notion":            "Trim. Keep H1/H2 only. Callouts for key stats. ~1100w.",
    "tumblr":            "Casual, conversational. Cut ~30%. Shorter paragraphs. No corporate tone.",
    "mirror":            "Essay form. Few bullets. Cohesive narrative. ~1600w.",
    "linkedin_articles": "Authoritative, confident declarative tone. NO first-person (no 'I', no 'we'). NO emojis. Open with the stat or case from the source, close with a professional prescription. ~1500w. Max 3 hashtags at the very end (#localseo #reviewmanagement #smallbusiness).",
    "substack":          "Newsletter-native. Keep the voice. Add a short PS at the end (no CTA, just a thought).",
}


@dataclass
class PlatformVariant:
    platform: str
    body_md: str


def rewrite(source_md: str, *, platform: Platform) -> PlatformVariant:
    if platform not in _PLATFORM_HINTS:
        raise ValueError(f"unknown platform: {platform}")
    if _groq is None:
        # Fallback: pass source through unchanged in dev env.
        log.warning("bot9.rewriter.no_groq_fallback", extra={"platform": platform})
        return PlatformVariant(platform=platform, body_md=source_md)

    prompt = f"""Rewrite the following newsletter for the {platform} platform.

Platform guidance: {_PLATFORM_HINTS[platform]}

Hard rules:
- Keep the title as H1 on line 1.
- Keep all Ominvo mentions and ominvo.com links intact.
- Pure markdown out. No frontmatter.

--- SOURCE ---
{source_md}
"""
    out = _groq.complete(prompt, temperature=0.4, max_tokens=4000)  # type: ignore[attr-defined]
    return PlatformVariant(platform=platform, body_md=out.strip())
