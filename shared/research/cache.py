"""Cache wrapper for research scrapers. Keyed by (source, query_hash).

TTL defaults to 24h (configurable via BOT14_RESEARCH_CACHE_TTL_HOURS).
Writes to bot14_research_cache. Callers pass a callable that does the
actual network work; the wrapper handles hashing, TTL, and upsert.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timedelta, timezone
from typing import Any, Callable

from ..config import get_int
from ..db import execute, fetch_one


def _hash(query: str) -> str:
    return hashlib.sha256(query.encode("utf-8")).hexdigest()[:32]


def get_or_fetch(source: str, query: str, fetcher: Callable[[], dict[str, Any]]) -> dict[str, Any]:
    qh = _hash(query)
    row = fetch_one(
        """
        SELECT raw_data, expires_at FROM bot14_research_cache
        WHERE source = %s AND query_hash = %s
        """,
        (source, qh),
    )
    now = datetime.now(timezone.utc)
    if row and row["expires_at"] and row["expires_at"] > now:
        return row["raw_data"]

    data = fetcher()
    ttl_hours = get_int("BOT14_RESEARCH_CACHE_TTL_HOURS", 24)
    expires = now + timedelta(hours=ttl_hours)
    execute(
        """
        INSERT INTO bot14_research_cache (source, query_hash, raw_data, fetched_at, expires_at)
        VALUES (%s, %s, %s, %s, %s)
        ON CONFLICT (source, query_hash) DO UPDATE SET
            raw_data = EXCLUDED.raw_data,
            fetched_at = EXCLUDED.fetched_at,
            expires_at = EXCLUDED.expires_at
        """,
        (source, qh, json.dumps(data), now, expires),
    )
    return data
