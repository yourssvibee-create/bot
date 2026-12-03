"""Public email extractor — scrapes bio + website footer via Firecrawl.

No paid data brokers. Regex-only, with Groq disambiguation only when
multiple candidates are found in the bio/footer page.
"""
from __future__ import annotations

import re
from typing import Any

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot8.qualify.email")

_EMAIL = re.compile(r"[\w\.\-+]+@(?:[\w\-]+\.)+[a-zA-Z]{2,}")

_SKIP_DOMAINS = {
    "sentry.io", "mailchimp.com", "example.com", "test.com",
    "no-reply.com", "noreply.com", "hey.com", "google.com", "gmail-dot-com",
}


def _firecrawl_key() -> str | None:
    k = get("FIRECRAWL_API_KEY")
    return None if is_placeholder(k) else k


def extract(prospect: dict[str, Any]) -> str | None:
    """Returns an email or None. Never raises."""
    bio = (prospect.get("bio") or "")
    m = _EMAIL.search(bio)
    if m and _plausible(m.group(0)):
        return m.group(0).lower()

    url = prospect.get("profile_url")
    website = _website_from_bio(bio) or prospect.get("website")
    for target in filter(None, [website, url]):
        try:
            page = _firecrawl_scrape(target)
        except Exception as e:  # noqa: BLE001
            log.debug("firecrawl scrape %s failed: %s", target, e)
            continue
        if not page:
            continue
        candidates = [e for e in _EMAIL.findall(page) if _plausible(e)]
        if candidates:
            # Prefer domain-match to prospect's website, else first candidate.
            if website:
                dom = _domain(website)
                for c in candidates:
                    if c.lower().endswith("@" + dom):
                        return c.lower()
            return candidates[0].lower()
    return None


def _firecrawl_scrape(url: str) -> str | None:
    key = _firecrawl_key()
    if not key:
        return None
    r = httpx.post(
        "https://api.firecrawl.dev/v1/scrape",
        headers={"Authorization": f"Bearer {key}"},
        json={"url": url, "formats": ["markdown"]},
        timeout=30,
    )
    if r.status_code != 200:
        return None
    data = r.json().get("data") or {}
    return data.get("markdown") or ""


def _website_from_bio(bio: str) -> str | None:
    m = re.search(r"https?://[\w\-.]+(?:/[\w\-./%?=&#+]*)?", bio or "")
    return m.group(0) if m else None


def _domain(url: str) -> str:
    m = re.match(r"https?://(?:www\.)?([^/]+)", url or "")
    return (m.group(1) if m else url).lower()


def _plausible(email: str) -> bool:
    if "@" not in email:
        return False
    dom = email.rsplit("@", 1)[1].lower()
    if dom in _SKIP_DOMAINS:
        return False
    if any(s in email.lower() for s in ("@2x", "sentry", "jpeg", "png", "cdn")):
        return False
    return True
