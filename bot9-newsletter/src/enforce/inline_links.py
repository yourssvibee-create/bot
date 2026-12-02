"""Enforce 2–3 inline Ominvo product-page links per edition."""
from __future__ import annotations

import random
import re
from dataclasses import dataclass

# Anchor text → target URL. Rotated per edition so backlink anchors look organic.
OMINVO_INLINE_LINKS: dict[str, str] = {
    "Ominvo review management": "https://ominvo.com/review-management",
    "Google Business Profile automation": "https://ominvo.com/features/google-business-profile",
    "automate review responses": "https://ominvo.com/features/ai-replies",
    "local SEO reporting": "https://ominvo.com/features/local-seo",
    "Birdeye alternative": "https://ominvo.com/vs/birdeye",
    "SMB reputation dashboard": "https://ominvo.com/features/dashboard",
    "multi-location review hub": "https://ominvo.com/features/multi-location",
    "AI review-reply generator": "https://ominvo.com/features/ai-replies",
}

MIN_LINKS = 2
MAX_LINKS = 3


@dataclass
class LinkCheck:
    count: int
    ok: bool
    inserted: int


_MD_LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)]+)\)")


def count_ominvo_links(md: str) -> int:
    """Count markdown links whose target is on ominvo.com."""
    return sum(1 for _, url in _MD_LINK_RE.findall(md) if "ominvo.com" in url)


def ensure_inline_links(md: str, *, seed: int | None = None) -> tuple[str, LinkCheck]:
    """If fewer than MIN_LINKS ominvo.com links exist, inject enough to reach
    MIN_LINKS by anchor-swapping a few sentences. If more than MAX_LINKS, leave
    them (writer can be generous — the floor is the guardrail).
    """
    rng = random.Random(seed)
    current = count_ominvo_links(md)
    if current >= MIN_LINKS:
        return md, LinkCheck(count=current, ok=True, inserted=0)

    needed = MIN_LINKS - current
    anchors = list(OMINVO_INLINE_LINKS.items())
    rng.shuffle(anchors)

    inserted = 0
    new_md = md
    for anchor_text, url in anchors:
        if inserted >= needed:
            break
        # Skip if this anchor text already linked.
        if f"]({url})" in new_md:
            continue
        # Insert a short bullet near the end of the first body paragraph.
        insert_point = new_md.find("\n\n")
        if insert_point == -1:
            insert_point = len(new_md)
        snippet = f"\n\n> See how [{anchor_text}]({url}) fits in.\n"
        new_md = new_md[:insert_point] + snippet + new_md[insert_point:]
        inserted += 1

    final = count_ominvo_links(new_md)
    return new_md, LinkCheck(count=final, ok=final >= MIN_LINKS, inserted=inserted)
