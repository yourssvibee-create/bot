"""Hard-gate enforcement — canonical tag, inline Ominvo links, author bio.

Every publisher MUST route its outgoing HTML/markdown through
`enforce.apply(...)`. Any publisher that skips the gate is a code smell.
"""
from .canonical import enforce_canonical, canonical_for_slug
from .inline_links import ensure_inline_links, OMINVO_INLINE_LINKS
from .bio import AUTHOR_BIO_MD, AUTHOR_BIO_HTML, append_bio
from .combined import apply

__all__ = [
    "enforce_canonical",
    "canonical_for_slug",
    "ensure_inline_links",
    "OMINVO_INLINE_LINKS",
    "AUTHOR_BIO_MD",
    "AUTHOR_BIO_HTML",
    "append_bio",
    "apply",
]
