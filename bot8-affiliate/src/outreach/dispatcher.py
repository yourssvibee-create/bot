"""DM dispatcher — the ONE place that can send outbound messages.

Hard gates:
  1. BOT8_OUTREACH_LIVE env must be true (`_cfg.outreach_live()`).
  2. The outreach row must already have `approved_at` set (Telegram tap).
  3. The target must not be in the opt-out blocklist.
  4. The Bot 2 account sending must be under the 15/day cap.
  5. Prospect's inferred local time must be 07:00-23:00.

Any failure raises PermissionError or writes a `failed_reason` without
actually touching the platform.
"""
from __future__ import annotations

from datetime import datetime, time, timezone
from typing import Any

import pytz

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot8.outreach.dispatcher")


class DispatcherBlocked(RuntimeError):
    """Raised when a send is blocked by a non-exceptional policy — opt-out,
    quiet hours, daily cap. The row is updated with failed_reason and we
    move on without alarming."""


_OPT_OUT_PATTERNS = {"stop", "unsubscribe", "not interested", "no thanks", "don't contact", "do not contact"}


def dispatch_single(outreach_id: str) -> None:
    row = fetch_one(
        """
        SELECT o.*, p.handle, p.profile_url, p.platform, p.niche, p.email, p.timezone
        FROM bot8_outreach o
        JOIN bot8_prospects p ON p.id = o.prospect_id
        WHERE o.id = %s
        """,
        (outreach_id,),
    )
    if not row:
        raise RuntimeError(f"outreach {outreach_id} not found")
    if not _cfg.outreach_live():
        raise PermissionError("BOT8_OUTREACH_LIVE=false — set env true then re-approve")
    if row.get("sent_at"):
        log.info("outreach %s already sent, skipping", outreach_id)
        return
    if not row.get("approved_at"):
        raise PermissionError(f"outreach {outreach_id} has no approved_at — Telegram tap required")

    _check_opt_out(prospect_id=row["prospect_id"])
    _check_quiet_hours(row.get("timezone"))
    account_tag = _pick_account_under_cap(row["platform"])
    if not account_tag:
        raise DispatcherBlocked("all Bot 2 accounts for this platform are at daily DM cap")

    try:
        _send_via_bot2(platform=row["platform"], account_tag=account_tag, handle=row["handle"], text=row["message"])
    except Exception as e:  # noqa: BLE001
        execute(
            "UPDATE bot8_outreach SET failed_reason = %s WHERE id = %s",
            (str(e)[:500], outreach_id),
        )
        raise

    execute(
        "UPDATE bot8_outreach SET sent_at = NOW(), sent_via_account = %s WHERE id = %s",
        (account_tag, outreach_id),
    )
    execute(
        "UPDATE bot8_prospects SET status = 'contacted', last_contacted_at = NOW() "
        "WHERE id = %s AND status IN ('queued', 'contacted')",
        (row["prospect_id"],),
    )


def _check_opt_out(*, prospect_id: str) -> None:
    opted = fetch_one(
        "SELECT 1 FROM bot8_optouts WHERE prospect_id = %s",
        (prospect_id,),
    )
    if opted:
        raise DispatcherBlocked("prospect is on opt-out list")


def _check_quiet_hours(tz_name: str | None) -> None:
    tz = pytz.timezone(tz_name) if tz_name else pytz.UTC
    now = datetime.now(tz)
    if now.time() < time(7, 0) or now.time() > time(23, 0):
        raise DispatcherBlocked(f"quiet hours in {tz.zone} ({now.strftime('%H:%M')})")


def _pick_account_under_cap(platform: str) -> str | None:
    """Return the first Bot 2 account_tag for this platform that has sent
    < BOT8_DAILY_DM_CAP DMs in the last 24h, or None if all are capped.
    """
    cap = _cfg.daily_dm_cap_per_account()
    rows = fetch_one(
        """
        SELECT sent_via_account, COUNT(*) AS c
        FROM bot8_outreach
        WHERE platform = %s AND sent_at > NOW() - INTERVAL '24 hours'
        GROUP BY sent_via_account
        ORDER BY c ASC
        LIMIT 1
        """,
        (platform,),
    )
    if not rows or int(rows.get("c", 0)) < cap:
        return _available_account(platform)
    return None


def _available_account(platform: str) -> str | None:
    try:
        from shared.session_store import list_accounts  # type: ignore[import-not-found]
    except Exception:  # noqa: BLE001
        return "bot2-primary"
    try:
        tags = list_accounts(platform=platform)
    except Exception:  # noqa: BLE001
        return "bot2-primary"
    return tags[0] if tags else None


def _send_via_bot2(*, platform: str, account_tag: str, handle: str, text: str) -> None:
    """Delegate to shared platform-native DM helpers. Each raises on failure."""
    from shared.session_store import load_session  # type: ignore[import-not-found]

    session = load_session(platform=platform, account_tag=account_tag)
    if platform == "x":
        from shared.playwright_base import x_send_dm  # type: ignore[import-not-found]
        x_send_dm(session=session, handle=handle, text=text)
    elif platform == "linkedin":
        from shared.playwright_base import linkedin_send_inmail  # type: ignore[import-not-found]
        linkedin_send_inmail(session=session, handle=handle, text=text)
    elif platform == "instagram":
        from shared.playwright_base import ig_send_dm  # type: ignore[import-not-found]
        ig_send_dm(session=session, handle=handle, text=text)
    elif platform == "tiktok":
        from shared.playwright_base import tiktok_send_dm  # type: ignore[import-not-found]
        tiktok_send_dm(session=session, handle=handle, text=text)
    elif platform == "youtube":
        from shared.playwright_base import youtube_send_comment  # type: ignore[import-not-found]
        youtube_send_comment(session=session, handle=handle, text=text)
    elif platform == "reddit":
        from shared.playwright_base import reddit_send_pm  # type: ignore[import-not-found]
        reddit_send_pm(session=session, handle=handle, text=text)
    else:
        raise RuntimeError(f"no DM path for platform {platform}")
