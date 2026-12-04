"""Warm-backup queue. One backup account per platform, aged ≥14 days,
device profile locked, proxy assigned, zero posts. When a primary flips
to `dead`, `promote_backup(platform)` atomically swaps roles.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

from ..db import execute, fetch_one
from ..logging import get_logger

log = get_logger("resilience.backup_queue")

WARMUP_DAYS = 14


def get_primary(platform: str) -> Optional[dict]:
    return fetch_one(
        "SELECT * FROM bot11_accounts WHERE platform=%s AND role='primary' LIMIT 1",
        (platform,),
    )


def get_warm_backup(platform: str) -> Optional[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=WARMUP_DAYS)
    return fetch_one(
        """
        SELECT * FROM bot11_accounts
        WHERE platform = %s
          AND role = 'backup'
          AND created_at <= %s
          AND warmup_complete_at IS NOT NULL
          AND banned_at IS NULL
        ORDER BY created_at ASC
        LIMIT 1
        """,
        (platform, cutoff),
    )


def promote_backup(platform: str) -> Optional[str]:
    """Flip current primary → dead, warm backup → primary. Returns the
    newly-promoted account id, or None if no warm backup exists."""
    backup = get_warm_backup(platform)
    if not backup:
        log.warning("backup.none_warm_available platform=%s", platform)
        return None
    primary = get_primary(platform)
    if primary:
        execute(
            "UPDATE bot11_accounts SET role='dead', banned_at=NOW() WHERE id=%s",
            (primary["id"],),
        )
    execute(
        "UPDATE bot11_accounts SET role='primary' WHERE id=%s",
        (backup["id"],),
    )
    log.info(
        "backup.promoted platform=%s new_primary=%s (old=%s)",
        platform, backup["username"], primary["username"] if primary else None,
    )
    return backup["id"]
