"""Reply monitor — polls DM inboxes every 2h, classifies replies, and
either queues an onboarding card (yes), writes to opt-out (no), or no-ops.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import notify as _notify
from src.llm import classify_reply

log = get_logger("bot8.outreach.reply_monitor")


def poll() -> dict[str, int]:
    """Walk every account's inbox, pair incoming messages with pending
    outreach rows, classify, and route the result."""
    counts = {"checked": 0, "replies": 0, "yes": 0, "no": 0, "maybe": 0}
    for platform, account_tag, handle, text, received_at in _inbox_items():
        counts["checked"] += 1
        row = _pending_outreach_for(platform, handle)
        if not row:
            continue
        counts["replies"] += 1
        label = classify_reply(text)
        execute(
            """
            UPDATE bot8_outreach
            SET reply = %s, reply_classification = %s, replied_at = %s
            WHERE id = %s
            """,
            (text[:4000], label, received_at, row["id"]),
        )
        counts[label] = counts.get(label, 0) + 1
        if label == "no":
            execute(
                "INSERT INTO bot8_optouts(prospect_id, reason, added_at) VALUES (%s, %s, NOW()) "
                "ON CONFLICT (prospect_id) DO NOTHING",
                (row["prospect_id"], "reply:no"),
            )
            execute("UPDATE bot8_prospects SET status = 'rejected' WHERE id = %s", (row["prospect_id"],))
        elif label == "yes":
            prospect = fetch_one("SELECT * FROM bot8_prospects WHERE id = %s", (row["prospect_id"],))
            if prospect:
                _notify.send_onboard_card(
                    row["prospect_id"],
                    platform=prospect["platform"],
                    handle=prospect["handle"],
                    email=prospect.get("email"),
                    reply_snippet=text,
                )
                execute("UPDATE bot8_prospects SET status = 'replied' WHERE id = %s", (row["prospect_id"],))
        else:  # maybe
            execute("UPDATE bot8_prospects SET status = 'replied' WHERE id = %s", (row["prospect_id"],))
    log.info("reply_monitor: %s", counts)
    return counts


def _pending_outreach_for(platform: str, handle: str) -> dict[str, Any] | None:
    return fetch_one(
        """
        SELECT o.id, o.prospect_id
        FROM bot8_outreach o
        JOIN bot8_prospects p ON p.id = o.prospect_id
        WHERE p.platform = %s AND p.handle = %s
          AND o.sent_at IS NOT NULL
          AND o.reply_classification IS NULL
        ORDER BY o.sent_at DESC
        LIMIT 1
        """,
        (platform, handle),
    )


def _inbox_items():
    """Generator of (platform, account_tag, from_handle, text, received_at).
    Delegates to shared helpers; swallows per-account failures.
    """
    try:
        from shared.session_store import list_accounts, load_session  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return
    for platform in ("x", "linkedin", "instagram", "tiktok", "reddit"):
        try:
            tags = list_accounts(platform=platform)
        except Exception:  # noqa: BLE001
            continue
        for tag in tags:
            try:
                session = load_session(platform=platform, account_tag=tag)
                yield from _iter_inbox(platform, tag, session)
            except Exception as e:  # noqa: BLE001
                log.warning("inbox %s/%s failed: %s", platform, tag, e)
                continue


def _iter_inbox(platform: str, account_tag: str, session):
    """Dispatch to platform-specific inbox readers."""
    try:
        if platform == "x":
            from shared.playwright_base import x_fetch_inbox  # type: ignore[import-not-found]
            for h, t, when in x_fetch_inbox(session=session, since_hours=24):
                yield "x", account_tag, h, t, when
        elif platform == "linkedin":
            from shared.playwright_base import linkedin_fetch_inbox  # type: ignore[import-not-found]
            for h, t, when in linkedin_fetch_inbox(session=session, since_hours=24):
                yield "linkedin", account_tag, h, t, when
        elif platform == "instagram":
            from shared.playwright_base import ig_fetch_inbox  # type: ignore[import-not-found]
            for h, t, when in ig_fetch_inbox(session=session, since_hours=24):
                yield "instagram", account_tag, h, t, when
        elif platform == "tiktok":
            from shared.playwright_base import tiktok_fetch_inbox  # type: ignore[import-not-found]
            for h, t, when in tiktok_fetch_inbox(session=session, since_hours=24):
                yield "tiktok", account_tag, h, t, when
        elif platform == "reddit":
            from shared.playwright_base import reddit_fetch_inbox  # type: ignore[import-not-found]
            for h, t, when in reddit_fetch_inbox(session=session, since_hours=24):
                yield "reddit", account_tag, h, t, when
    except ImportError:
        return
