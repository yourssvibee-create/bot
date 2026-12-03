"""Platform-specific title + description + hashtag sets.

Rules distilled from 2026 research:

  YouTube Shorts  — title = hook verbatim, ≤60 chars; description = 2 lines
                    + 3-5 niche hashtags.
  TikTok          — first-frame text overlay = hook; caption = CTA; 3-5 niche
                    hashtags + 1 trending hashtag.
  IG Reels        — visual reaction hook; caption drives saves; 2-3 hashtags
                    in caption.
  FB Reels        — mirror IG.
  Pinterest       — title front-loads primary keyword, ≤40 chars to keyword,
                    ≤100 total; description 150-300 chars, keyword in first
                    50-75 chars, ends with CTA; 2-5 hashtags.
  Behance         — case-study description, strong visual hierarchy, link to
                    marketplace listing.
  Instagram post  — carousel caption drives saves; 3-5 hashtags.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class TitleDescriptor:
    platform: str
    title: str
    description: str
    hashtags: list[str] = field(default_factory=list)
    first_frame_overlay: Optional[str] = None   # TikTok / Reels
    cta: Optional[str] = None


_PLATFORM_LIMITS = {
    "youtube_shorts": {"title": 60, "desc": 280},
    "tiktok":         {"title": 100, "desc": 150},
    "ig_reels":       {"title": 125, "desc": 2200},
    "fb_reels":       {"title": 125, "desc": 2200},
    "pinterest":      {"title": 100, "desc": 500},
    "behance":        {"title": 150, "desc": 3000},
    "instagram":      {"title": 125, "desc": 2200},
}


def _trim(s: str, n: int) -> str:
    s = (s or "").strip()
    if len(s) <= n:
        return s
    cut = s[: n - 1].rsplit(" ", 1)[0]
    return (cut + "…")[:n]


def _norm_hashtag(tag: str) -> str:
    tag = tag.strip().lstrip("#")
    tag = "".join(c for c in tag if c.isalnum() or c == "_")
    return f"#{tag}" if tag else ""


def title_description(
    *,
    platform: str,
    hook: str,
    body: str,
    niche_hashtags: list[str],
    trending_hashtag: Optional[str] = None,
    keyword: Optional[str] = None,
    cta: Optional[str] = None,
    link: Optional[str] = None,
) -> TitleDescriptor:
    """Return a per-platform title/description/hashtag bundle.

    `hook` is the stop-scroll line (also used as first-frame overlay on
    short-form). `body` is 1-2 sentences of substance. `keyword` is the
    SEO keyword for Pinterest / YouTube. `link` is appended to descriptions
    where the platform allows it (not Pinterest/Behance — the pin itself
    carries the link)."""
    plat = platform.lower()
    limits = _PLATFORM_LIMITS.get(plat, {"title": 100, "desc": 500})
    niche_tags = [_norm_hashtag(t) for t in (niche_hashtags or []) if t]
    niche_tags = [t for t in niche_tags if t][:5]
    trend_tag = _norm_hashtag(trending_hashtag) if trending_hashtag else None

    if plat == "youtube_shorts":
        title = _trim(hook, limits["title"])
        desc_lines = [body.strip()]
        if link:
            desc_lines.append(link)
        tags = (niche_tags[:5])
        description = _trim("\n".join(desc_lines) + "\n\n" + " ".join(tags),
                            limits["desc"])
        return TitleDescriptor("youtube_shorts", title, description, tags, hook, cta)

    if plat == "tiktok":
        title = _trim(hook, limits["title"])
        tags = niche_tags[:5] + ([trend_tag] if trend_tag else [])
        caption_body = (cta or body).strip()
        description = _trim(caption_body + " " + " ".join(tags), limits["desc"])
        return TitleDescriptor("tiktok", title, description, tags,
                               first_frame_overlay=hook, cta=cta)

    if plat in ("ig_reels", "fb_reels", "instagram"):
        title = _trim(hook, limits["title"])
        tags = niche_tags[:3]
        caption = (body.strip() + ("\n\n" + cta if cta else "") +
                   "\n\n" + " ".join(tags))
        description = _trim(caption, limits["desc"])
        return TitleDescriptor(plat, title, description, tags,
                               first_frame_overlay=hook, cta=cta)

    if plat == "pinterest":
        kw = (keyword or "").strip()
        if kw and not hook.lower().startswith(kw.lower()):
            title_raw = f"{kw} — {hook}"
        else:
            title_raw = hook or kw
        title = _trim(title_raw, limits["title"])
        # Keyword in first 50-75 chars, CTA at the end.
        lead = kw if kw else body[:60]
        close = cta or "Save for later · Shop now"
        desc_raw = f"{lead}. {body.strip()} {close}".strip()
        description = _trim(desc_raw, 300 if limits["desc"] >= 300 else limits["desc"])
        if len(description) < 150 and len(body) >= 80:
            # Pad to the sweet spot.
            description = _trim(desc_raw + " " + body, 300)
        tags = niche_tags[:5]
        return TitleDescriptor("pinterest", title, description, tags, cta=cta)

    if plat == "behance":
        kw = (keyword or "").strip()
        title = _trim(f"{kw} · {hook}" if kw else hook, limits["title"])
        description = _trim(body.strip() + (f"\n\nAvailable: {link}" if link else ""),
                            limits["desc"])
        return TitleDescriptor("behance", title, description, niche_tags[:5], cta=cta)

    # Generic fallback.
    title = _trim(hook, limits["title"])
    description = _trim(body + ("\n\n" + " ".join(niche_tags[:5])), limits["desc"])
    return TitleDescriptor(plat, title, description, niche_tags[:5], cta=cta)
