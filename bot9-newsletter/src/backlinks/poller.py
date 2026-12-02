"""Backlink poller: 24h after dispatch, fetch each published platform URL,
verify (a) the page is live, (b) the rel=canonical still points at ominvo.com.

Records results into bot9_backlinks. Firecrawl wiring deferred — the SQL
layer is ready and the function signature is stable.
"""
from __future__ import annotations

from dataclasses import dataclass

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src.enforce.canonical import canonical_for_slug, extract_canonical

log = get_logger("bot9.backlinks")


@dataclass
class BacklinkCheck:
    edition_id: int
    platform: str
    url: str
    is_live: bool
    is_canonical: bool


def pending_rows() -> list[dict]:
    return fetch_all(
        """
        SELECT r.edition_id, r.platform, r.platform_url, e.slug
        FROM bot9_republishes r
        JOIN bot9_editions e ON e.id = r.edition_id
        WHERE r.status='published'
          AND r.platform_url IS NOT NULL
          AND r.published_at < now() - interval '1 hour'
          AND NOT EXISTS (
            SELECT 1 FROM bot9_backlinks b
            WHERE b.edition_id = r.edition_id
              AND b.platform   = r.platform
              AND b.backlink_url = r.platform_url
          )
        """
    )


def record(check: BacklinkCheck, target: str) -> None:
    execute(
        """
        INSERT INTO bot9_backlinks
            (edition_id, platform, backlink_url, target_url, is_live, is_canonical)
        VALUES (%s, %s, %s, %s, %s, %s)
        ON CONFLICT (edition_id, platform, backlink_url) DO UPDATE SET
            is_live = EXCLUDED.is_live,
            is_canonical = EXCLUDED.is_canonical,
            last_checked_at = now()
        """,
        (check.edition_id, check.platform, check.url, target, check.is_live, check.is_canonical),
    )


def check_one(*, edition_id: int, platform: str, url: str, slug: str) -> BacklinkCheck:
    """Fetch `url` and verify the canonical points at ominvo.com/<slug>.

    Firecrawl scraping is deferred — this scaffold returns a conservative
    `is_live=False, is_canonical=False` and the caller's error log will show
    the stub. When Firecrawl is wired, replace the body with a scrape + the
    `extract_canonical` call already imported.
    """
    target = canonical_for_slug(slug)
    # TODO: scrape = firecrawl_client.scrape(url); html = scrape.html
    # found = extract_canonical(html); is_canonical = (found == target)
    log.info("bot9.backlinks.stub", extra={"url": url, "target": target})
    return BacklinkCheck(
        edition_id=edition_id,
        platform=platform,
        url=url,
        is_live=False,
        is_canonical=False,
    )


def run() -> int:
    """Return number of rows checked."""
    rows = pending_rows()
    for r in rows:
        chk = check_one(
            edition_id=r["edition_id"],
            platform=r["platform"],
            url=r["platform_url"],
            slug=r["slug"],
        )
        record(chk, canonical_for_slug(r["slug"]))
    return len(rows)
