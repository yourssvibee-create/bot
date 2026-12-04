"""Apollo.io enricher — adds email + decision-maker role to raw prospects.

Uses Apollo free tier (10k credits/mo). Caller is responsible for rate limiting.
"""
from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .. import config

APOLLO_ENRICH = "https://api.apollo.io/v1/people/match"


def _key() -> str:
    return config.get("BOT17_APOLLO_API_KEY", required=True)  # type: ignore[return-value]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=15))
def enrich(*, domain: str | None = None, name: str | None = None) -> dict[str, Any]:
    """Return dict with email, title, person_name — or {} if no match / no key."""
    if not config.has_apollo():
        return {}
    r = httpx.post(
        APOLLO_ENRICH,
        headers={"X-Api-Key": _key(), "Content-Type": "application/json"},
        json={k: v for k, v in {"domain": domain, "name": name}.items() if v},
        timeout=30,
    )
    if r.status_code == 404:
        return {}
    r.raise_for_status()
    person = (r.json() or {}).get("person") or {}
    if not person:
        return {}
    return {
        "email": person.get("email"),
        "title": person.get("title"),
        "person_name": person.get("name"),
        "linkedin_url": person.get("linkedin_url"),
    }
