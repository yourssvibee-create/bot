"""Bridge from bot2's adapter layer to shared.social telemetry + rate limiter.

Part 3 of the Dec 18 cutover. Instead of rewriting each of the 14 adapters,
we wrap at the dispatch boundary: every post attempt (API or Playwright)
flows through this bridge, which

  1. consults ``shared.social.state`` (per-bot per-platform rate limiter +
     circuit breaker) BEFORE the attempt so the cross-bot pool sees us;
  2. writes a ``social_post_log`` row via ``shared.social.db.log_post`` after
     the attempt, with ``bot_id='bot2'`` and the resolved account handle;
  3. upserts ``social_account_registry`` on success so the shared pool
     knows which handle bot2 is posting as.

If ``shared.social.db`` is unavailable, the row is appended to
``/tmp/social_post_buffer.jsonl`` and shipped on the next successful DB
write. Posting is never blocked by a telemetry failure.
"""
from __future__ import annotations

import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

from shared.logging import get_logger

log = get_logger("bot2.shared_bridge")

BOT_ID = "bot2"

# Daily caps used by the shared rate-limiter check. Loose by design — bot2
# already enforces tight per-platform caps via safety.allowed; this is just
# so the cross-bot pool has visibility into bot2's traffic.
_DEFAULT_RPM = 10
_DEFAULT_DAILY_CAP = 50

# Rough per-platform daily caps (bot2's own safety.py sets the hard limit;
# these just keep the shared pool's view sane).
_DAILY_CAPS: dict[str, int] = {
    "facebook": 10, "instagram": 10, "linkedin": 10, "medium": 5,
    "nextdoor": 5, "pinterest": 25, "producthunt": 2, "quora": 6,
    "reddit": 10, "threads": 10, "tiktok": 10, "x": 50, "youtube": 3,
    "bluesky": 25,
}


_BUFFER_PATH = Path(tempfile.gettempdir()) / "social_post_buffer.jsonl"


def _env_handle(platform: str) -> str | None:
    """Best-effort read of the handle this bot posts as on ``platform``."""
    candidates = {
        "facebook":  ["FACEBOOK_PAGE_NAME", "FACEBOOK_EMAIL"],
        "instagram": ["INSTAGRAM_USERNAME"],
        "linkedin":  ["LINKEDIN_EMAIL"],
        "medium":    ["MEDIUM_USERNAME"],
        "nextdoor":  ["NEXTDOOR_EMAIL"],
        "pinterest": ["PINTEREST_USERNAME"],
        "quora":     ["QUORA_USERNAME"],
        "tiktok":    ["TIKTOK_USERNAME"],
        "x":         ["X_USERNAME"],
        "youtube":   ["YOUTUBE_CHANNEL_NAME"],
        "threads":   ["INSTAGRAM_USERNAME"],  # Threads auth rides IG.
        "reddit":    ["REDDIT_USERNAME"],
        "bluesky":   ["BLUESKY_HANDLE"],
        "producthunt": ["PRODUCTHUNT_USERNAME"],
    }
    for name in candidates.get(platform, []):
        v = os.environ.get(name)
        if v:
            return v
    return None


def preflight(platform: str) -> tuple[bool, str]:
    """Shared rate-limiter check before a post. Never raises — returns a reason."""
    try:
        from shared.social import state as social_state
        ok, reason = social_state.can_request(BOT_ID, platform, rpm=_DEFAULT_RPM)
        if not ok:
            return False, reason
        ok, reason = social_state.can_post(
            BOT_ID, platform,
            daily_cap=_DAILY_CAPS.get(platform, _DEFAULT_DAILY_CAP),
        )
        if not ok:
            return False, reason
        social_state.record_request(BOT_ID, platform)
        return True, ""
    except Exception as e:
        log.warning("preflight_fail", extra={"platform": platform, "err": str(e)[:200]})
        return True, ""  # fail open — never block posting on bridge error


def _buffer_locally(row: dict[str, Any]) -> None:
    try:
        with _BUFFER_PATH.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, default=str) + "\n")
    except Exception:
        pass


def _flush_buffer() -> None:
    """Replay buffered rows against shared.social.db on the next good write."""
    if not _BUFFER_PATH.exists():
        return
    try:
        from shared.social import db as social_db
        lines = _BUFFER_PATH.read_text(encoding="utf-8").splitlines()
        _BUFFER_PATH.unlink(missing_ok=True)
        for line in lines:
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                social_db.log_post(**row)
            except Exception:
                _buffer_locally(row if isinstance(row, dict) else {"raw": line})
    except Exception:
        pass


def log_attempt(
    *,
    platform: str,
    method: str,
    success: bool,
    post_id: str | None,
    external_url: str | None,
    error_code: str | None,
    error_msg: str | None,
    latency_ms: int,
    payload: dict[str, Any] | None,
) -> None:
    """Write telemetry + bump shared account state. Never raises."""
    handle = _env_handle(platform)
    row = {
        "bot_id": BOT_ID,
        "platform": platform,
        "account_id": handle,
        "action": f"post:{method}",
        "post_id": post_id,
        "success": success,
        "error_code": error_code,
        "error_msg": (error_msg or "")[:400] or None,
        "latency_ms": latency_ms,
        "payload": dict(payload or {}, external_url=external_url),
    }
    try:
        from shared.social import db as social_db, state as social_state
        social_db.log_post(**row)
        if success:
            social_state.record_post(BOT_ID, platform)
            social_state.record_success(BOT_ID, platform)
            try:
                social_db.upsert_account(
                    bot_id=BOT_ID, platform=platform,
                    account_handle=handle, account_id=handle,
                    current_expires_at=None, status="healthy",
                    notes=None,
                )
                social_db.mark_post_success(BOT_ID, platform)
            except Exception as e:  # pragma: no cover
                log.warning("upsert_fail",
                            extra={"platform": platform, "err": str(e)[:200]})
        else:
            social_state.record_failure(BOT_ID, platform)
        _flush_buffer()
    except Exception as e:
        log.warning("shared_log_fail",
                    extra={"platform": platform, "err": str(e)[:200]})
        _buffer_locally(row)
