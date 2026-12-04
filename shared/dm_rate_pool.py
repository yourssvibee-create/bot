"""Cross-bot DM rate pool for Bot 2's shared accounts.

Brief rule (Bot 8 voice pack, "Rate limits + guardrails"):
    15 DMs/account/day, shared across Bot 1 + Bot 2 + Bot 8 + Bot 9.

Bot 2's X / LinkedIn / YouTube / TikTok / Instagram accounts serve as
the egress for every outbound DM any of the four bots sends. Counting
only one bot's sends under-counts the shared surface, so this module
owns a `shared_dm_sends` ledger every bot writes to right after a
successful send, and every bot reads from before picking an account.

Rate limit is a sliding 24h window per (platform, account_tag). Accounts
near the cap are skipped by the picker; if every account on a platform
is capped, the caller gets None and the outreach row is parked for the
next window.

account_tag is Bot 2's internal label for a specific login (e.g.
'x_ominvo_main', 'li_ominvo_team'). Each bot picks a tag from this pool
rather than owning its own account roster.
"""
from __future__ import annotations

from typing import Optional

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

log = get_logger("shared.dm_rate_pool")

DEFAULT_DAILY_CAP = 15


async def record_send(
    *,
    platform: str,
    account_tag: str,
    origin_bot: str,
    prospect_ref: Optional[str] = None,
) -> None:
    """Append one row to the ledger. Call AFTER a confirmed send."""
    await execute(
        """
        INSERT INTO shared_dm_sends
          (platform, account_tag, origin_bot, prospect_ref, sent_at)
        VALUES (%s, %s, %s, %s, NOW())
        """,
        (platform, account_tag, origin_bot, prospect_ref),
    )


async def sends_in_window(*, platform: str, account_tag: str, hours: int = 24) -> int:
    row = await fetch_one(
        """
        SELECT COUNT(*) AS n
          FROM shared_dm_sends
         WHERE platform = %s AND account_tag = %s
           AND sent_at > NOW() - (%s || ' hours')::interval
        """,
        (platform, account_tag, hours),
    )
    return int(row["n"]) if row else 0


async def pick_account(
    *,
    platform: str,
    candidate_tags: list[str],
    daily_cap: int = DEFAULT_DAILY_CAP,
) -> Optional[str]:
    """Pick the lowest-utilization account_tag for `platform` that is
    under `daily_cap`. Returns None if all are capped.

    `candidate_tags` is the caller's list of valid Bot 2 account tags
    for this platform — we never pick an account the caller doesn't
    know about.
    """
    if not candidate_tags:
        return None
    rows = await fetch_all(
        """
        SELECT account_tag, COUNT(*) AS c
          FROM shared_dm_sends
         WHERE platform = %s
           AND account_tag = ANY(%s)
           AND sent_at > NOW() - interval '24 hours'
         GROUP BY account_tag
        """,
        (platform, candidate_tags),
    )
    usage = {r["account_tag"]: int(r["c"]) for r in rows}
    # Any candidate not in `usage` has zero sends in the window.
    best: Optional[tuple[int, str]] = None
    for tag in candidate_tags:
        c = usage.get(tag, 0)
        if c >= daily_cap:
            continue
        if best is None or c < best[0]:
            best = (c, tag)
    if best is None:
        log.info("dm_rate_pool_all_capped platform=%s cap=%s", platform, daily_cap)
        return None
    return best[1]
