"""One-call enforcer invoked by every publisher.

Returns the enforced body plus a compliance summary that gets written to
`bot9_republishes` (canonical_set / bio_included / inline_link_count) so the
backlink poller can later verify the live page matches.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

from .bio import append_bio
from .canonical import canonical_for_slug, enforce_canonical
from .inline_links import count_ominvo_links, ensure_inline_links

Fmt = Literal["md", "html"]


@dataclass
class EnforcePayload:
    body: str
    canonical_url: str
    inline_link_count: int
    bio_included: bool
    canonical_inlined: bool   # True when canonical was embedded as a <link> tag
                              # (HTML only); for API platforms that take canonical
                              # as a separate field, the publisher reads
                              # `canonical_url` and passes it there.


def apply(body: str, *, slug: str, fmt: Fmt) -> EnforcePayload:
    """Apply canonical + inline-links + bio enforcement.

    For fmt="md": returns body with bio appended and >=2 ominvo links present.
    Canonical lives in `canonical_url` — publisher passes it to the platform
    API's canonical field.

    For fmt="html": returns body with <link rel=canonical> injected, plus bio.
    """
    if not body or not body.strip():
        raise ValueError("enforce.apply: empty body")

    url = canonical_for_slug(slug)

    # Step 1: inline-links floor (run on markdown form).
    if fmt == "md":
        body2, _ = ensure_inline_links(body)
    else:
        body2 = body  # HTML writers already have links baked in from the md source

    # Step 2: author bio.
    body3 = append_bio(body2, html=(fmt == "html"))

    # Step 3: canonical tag (HTML only).
    canonical_inlined = False
    if fmt == "html":
        res = enforce_canonical(body3, slug=slug)
        body3 = res.html
        canonical_inlined = True

    link_count = count_ominvo_links(body3) if fmt == "md" else body3.count("ominvo.com")
    bio_in = "Written by the team at" in body3

    if link_count < 2:
        raise ValueError(f"enforce.apply: inline-link floor not met (got {link_count})")
    if not bio_in:
        raise ValueError("enforce.apply: author bio missing after append")

    return EnforcePayload(
        body=body3,
        canonical_url=url,
        inline_link_count=link_count,
        bio_included=bio_in,
        canonical_inlined=canonical_inlined,
    )
