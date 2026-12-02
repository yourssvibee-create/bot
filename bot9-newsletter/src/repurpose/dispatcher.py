"""Hand off a published edition to Bot 2 (social factory) + Bot 5 (faceless video).

We don't import Bot 2/5 code directly — we write rows to their intake tables
so each bot's own scheduler picks them up on its normal cadence. This keeps
Bot 9 decoupled: if Bot 5 is down, the edition still ships.

Queue tables (owned by the consumer bots) are best-effort inserts. A missing
table is logged but not raised — repurpose is optional.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shared.db import execute, fetch_one
from shared.logging import get_logger

log = get_logger("bot9.repurpose")


@dataclass
class RepurposeHandoff:
    edition_id: int
    slug: str
    title: str
    canonical_url: str
    body_md: str
    featured_image_url: str | None


def _try_exec(sql: str, params: tuple[Any, ...]) -> bool:
    try:
        execute(sql, params)
        return True
    except Exception as e:
        log.warning("bot9.repurpose.insert_skipped", extra={"err": str(e)})
        return False


def dispatch_to_bot2(h: RepurposeHandoff) -> dict[str, bool]:
    """Fan out to Bot 2 formats: X thread, LinkedIn feed, Reddit, Quora, Pinterest."""
    results = {}

    # X / Threads / Bluesky — 10-tweet thread
    results["x_thread"] = _try_exec(
        """
        INSERT INTO bot2_content_queue
            (source_bot, source_ref, format, payload, status)
        VALUES ('bot9', %s, 'x_thread', %s, 'queued')
        ON CONFLICT DO NOTHING
        """,
        (
            str(h.edition_id),
            _thread_payload(h),
        ),
    )

    # LinkedIn long-form post (1500 char)
    results["linkedin_post"] = _try_exec(
        """
        INSERT INTO bot2_content_queue
            (source_bot, source_ref, format, payload, status)
        VALUES ('bot9', %s, 'linkedin_post', %s, 'queued')
        ON CONFLICT DO NOTHING
        """,
        (
            str(h.edition_id),
            _linkedin_payload(h),
        ),
    )

    # Reddit niche-value reply (enqueue; Bot 2 chooses subreddit)
    results["reddit_reply"] = _try_exec(
        """
        INSERT INTO bot2_content_queue
            (source_bot, source_ref, format, payload, status)
        VALUES ('bot9', %s, 'reddit_reply', %s, 'queued')
        ON CONFLICT DO NOTHING
        """,
        (
            str(h.edition_id),
            {"title": h.title, "canonical_url": h.canonical_url, "excerpt": _excerpt(h.body_md)},
        ),
    )

    # Quora long-form answer
    results["quora_answer"] = _try_exec(
        """
        INSERT INTO bot2_content_queue
            (source_bot, source_ref, format, payload, status)
        VALUES ('bot9', %s, 'quora_answer', %s, 'queued')
        ON CONFLICT DO NOTHING
        """,
        (
            str(h.edition_id),
            {"title": h.title, "canonical_url": h.canonical_url, "body_md": h.body_md},
        ),
    )

    # Pinterest — 10 pin graphics (payload says how many)
    results["pinterest_pins"] = _try_exec(
        """
        INSERT INTO bot2_content_queue
            (source_bot, source_ref, format, payload, status)
        VALUES ('bot9', %s, 'pinterest_pins', %s, 'queued')
        ON CONFLICT DO NOTHING
        """,
        (
            str(h.edition_id),
            {
                "count": 10,
                "title": h.title,
                "canonical_url": h.canonical_url,
                "featured_image_url": h.featured_image_url,
            },
        ),
    )

    return results


def dispatch_to_bot5(h: RepurposeHandoff) -> bool:
    """Queue one 5-minute faceless YouTube Short per edition."""
    return _try_exec(
        """
        INSERT INTO bot5_video_queue
            (source_bot, source_ref, style, payload, status)
        VALUES ('bot9', %s, 'faceless_short', %s, 'queued')
        ON CONFLICT DO NOTHING
        """,
        (
            str(h.edition_id),
            {
                "title": h.title,
                "canonical_url": h.canonical_url,
                "script_source_md": h.body_md,
                "target_length_sec": 300,
            },
        ),
    )


def dispatch(edition_id: int) -> dict[str, Any]:
    row = fetch_one(
        "SELECT id, slug, title, body_md, featured_image_url FROM bot9_editions WHERE id=%s",
        (edition_id,),
    )
    if not row:
        return {"ok": False, "error": "edition_not_found"}

    from src.enforce.canonical import canonical_for_slug
    h = RepurposeHandoff(
        edition_id=row["id"],
        slug=row["slug"],
        title=row["title"],
        canonical_url=canonical_for_slug(row["slug"]),
        body_md=row["body_md"],
        featured_image_url=row.get("featured_image_url"),
    )

    bot2 = dispatch_to_bot2(h)
    bot5 = dispatch_to_bot5(h)
    return {"ok": True, "bot2": bot2, "bot5": bot5}


# ─── Helpers ─────────────────────────────────────────────────────────────
def _excerpt(md: str, n: int = 240) -> str:
    text = md.lstrip("# ").strip()
    return text[:n] + ("…" if len(text) > n else "")


def _thread_payload(h: RepurposeHandoff) -> dict[str, Any]:
    return {
        "target_tweets": 10,
        "title": h.title,
        "canonical_url": h.canonical_url,
        "source_md": h.body_md,
    }


def _linkedin_payload(h: RepurposeHandoff) -> dict[str, Any]:
    return {
        "max_chars": 1500,
        "title": h.title,
        "canonical_url": h.canonical_url,
        "source_md": h.body_md,
    }
