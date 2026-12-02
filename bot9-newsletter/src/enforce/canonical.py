"""Canonical-tag enforcement.

The whole backlink strategy collapses if even one republish forgets the
canonical. This module is the single source of truth: every publisher
calls `enforce_canonical()` on its outgoing payload and `canonical_for_slug()`
to build the URL.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from src.config import canonical_base


_SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")


def canonical_for_slug(slug: str) -> str:
    if not _SLUG_RE.match(slug):
        raise ValueError(f"bad slug: {slug!r} (must be kebab-case lowercase)")
    return f"{canonical_base()}/{slug}"


@dataclass
class EnforceResult:
    html: str
    canonical_url: str
    had_tag: bool
    was_corrected: bool


_CANON_TAG_RE = re.compile(
    r'<link\s+[^>]*rel\s*=\s*["\']canonical["\'][^>]*>',
    re.IGNORECASE,
)


def enforce_canonical(html: str, *, slug: str) -> EnforceResult:
    """Guarantee exactly one <link rel="canonical"> pointing at ominvo.com/<slug>.
    Raises if html is empty.
    Platforms that don't accept <head> markup (Medium, Dev.to, Tumblr etc.) use
    `canonical_for_slug()` directly in their API payload's canonical field — the
    enforcer is only invoked for platforms that accept raw HTML.
    """
    if not html or not html.strip():
        raise ValueError("enforce_canonical: empty html")

    url = canonical_for_slug(slug)
    tag = f'<link rel="canonical" href="{url}" />'

    had = bool(_CANON_TAG_RE.search(html))
    corrected = False

    if had:
        new_html, n = _CANON_TAG_RE.subn(tag, html, count=1)
        # Strip any additional canonical tags — only one allowed.
        new_html = _CANON_TAG_RE.sub("", new_html)
        new_html = new_html.replace("", tag + "", 0)  # no-op if absent
        corrected = new_html != html
        return EnforceResult(new_html, url, had_tag=True, was_corrected=corrected)

    # Insert into <head> if present, else prepend.
    if re.search(r"<head[^>]*>", html, re.IGNORECASE):
        new_html = re.sub(
            r"(<head[^>]*>)", r"\1" + tag, html, count=1, flags=re.IGNORECASE
        )
        corrected = True
    else:
        new_html = tag + "\n" + html
        corrected = True

    return EnforceResult(new_html, url, had_tag=False, was_corrected=corrected)


def extract_canonical(html: str) -> str | None:
    """Return the href of the first <link rel=canonical> found, or None."""
    m = _CANON_TAG_RE.search(html)
    if not m:
        return None
    href = re.search(r'href\s*=\s*["\']([^"\']+)["\']', m.group(0), re.IGNORECASE)
    return href.group(1) if href else None
