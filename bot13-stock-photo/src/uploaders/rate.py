"""Per-platform daily upload rate limiter (hard cap).

Day boundary = UTC midnight. Reads bot13_uploads_today view (today's count)
and compares against config.platform_caps(). Call `check_daily_cap()` BEFORE
dispatch; call `record_dispatch()` only after a successful upload (the view
reads bot13_uploads.dispatched_at so the insert itself is what records it).
"""
from __future__ import annotations

from shared.db import fetch_one
from shared.logging import get_logger

from src.config import platform_caps

log = get_logger("bot13.uploaders.rate")


def check_daily_cap(platform: str) -> tuple[bool, str]:
    caps = platform_caps()
    cap = caps.get(platform)
    if cap is None:
        return (False, f"unknown_platform:{platform}")
    row = fetch_one(
        "SELECT COALESCE(n, 0) AS n FROM bot13_uploads_today WHERE platform=%s",
        (platform,),
    ) or {"n": 0}
    n = int(row["n"])
    if n >= cap:
        return (False, f"daily_cap_reached:{n}/{cap}")
    return (True, f"{n}/{cap}")


def record_dispatch(platform: str) -> None:
    """Placeholder — the actual record is the INSERT on bot13_uploads done by
    the per-platform uploader. This is here for symmetry with other bots'
    `shared.resilience.rate_limiter.record_use` interface.
    """
    log.debug("bot13.rate.dispatch", extra={"platform": platform})
