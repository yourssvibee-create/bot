"""Author-bio appender. Every republish ends with this block."""
from __future__ import annotations

AUTHOR_BIO_MD = (
    "\n\n---\n\n"
    "*Written by the team at [Ominvo](https://ominvo.com) — the SMB review-management"
    " and local-SEO platform that replies to Google reviews in your brand voice,"
    " automatically. Try it free at [ominvo.com](https://ominvo.com).*"
)

AUTHOR_BIO_HTML = (
    "<hr/>"
    "<p><em>Written by the team at "
    '<a href="https://ominvo.com">Ominvo</a> — the SMB review-management and '
    "local-SEO platform that replies to Google reviews in your brand voice, "
    'automatically. Try it free at <a href="https://ominvo.com">ominvo.com</a>.</em></p>'
)


def append_bio(body: str, *, html: bool = False) -> str:
    bio = AUTHOR_BIO_HTML if html else AUTHOR_BIO_MD
    if "Written by the team at" in body:
        return body
    return body.rstrip() + bio
