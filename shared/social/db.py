"""Supabase/Postgres writes for social pool."""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from typing import Any

from .. import db as _db


def _hash_payload(payload: dict[str, Any]) -> str:
    return hashlib.sha256(
        json.dumps(payload, sort_keys=True, default=str).encode()
    ).hexdigest()[:32]


def log_post(
    *,
    bot_id: str,
    platform: str,
    account_id: str | None,
    action: str,
    post_id: str | None,
    success: bool,
    error_code: str | None,
    error_msg: str | None,
    latency_ms: int,
    payload: dict[str, Any] | None,
) -> None:
    try:
        _db.execute(
            """
            insert into social_post_log
              (bot_id, platform, account_id, action, post_id, success,
               error_code, error_msg, latency_ms, payload_hash, raw_payload)
            values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
            """,
            (
                bot_id, platform, account_id, action, post_id, success,
                error_code, error_msg, latency_ms,
                _hash_payload(payload or {}),
                json.dumps(payload or {}, default=str),
            ),
        )
    except Exception:  # pragma: no cover — logging must not break posting
        pass


def log_token_rotation(
    *,
    bot_id: str,
    platform: str,
    account_id: str | None,
    rotation_type: str,
    old_expires_at: datetime | None,
    new_expires_at: datetime | None,
    success: bool,
    error: str | None,
) -> None:
    try:
        _db.execute(
            """
            insert into social_token_rotations
              (bot_id, platform, account_id, rotation_type,
               old_expires_at, new_expires_at, success, error)
            values (%s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (bot_id, platform, account_id, rotation_type,
             old_expires_at, new_expires_at, success, error),
        )
    except Exception:
        pass


def upsert_account(
    *,
    bot_id: str,
    platform: str,
    account_handle: str | None,
    account_id: str | None,
    current_expires_at: datetime | None,
    status: str = "healthy",
    notes: str | None = None,
) -> None:
    _db.execute(
        """
        insert into social_account_registry
          (bot_id, platform, account_handle, account_id,
           current_expires_at, status, notes)
        values (%s, %s, %s, %s, %s, %s, %s)
        on conflict (bot_id, platform) do update set
          account_handle = excluded.account_handle,
          account_id = excluded.account_id,
          current_expires_at = excluded.current_expires_at,
          status = excluded.status,
          notes = coalesce(excluded.notes, social_account_registry.notes)
        """,
        (bot_id, platform, account_handle, account_id,
         current_expires_at, status, notes),
    )


def mark_post_success(bot_id: str, platform: str) -> None:
    try:
        _db.execute(
            """
            update social_account_registry
               set last_post_at = now(),
                   posts_today = posts_today + 1
             where bot_id = %s and platform = %s
            """,
            (bot_id, platform),
        )
    except Exception:
        pass


def accounts_needing_refresh(window_hours: int = 168) -> list[dict[str, Any]]:
    return _db.fetch_all(
        """
        select bot_id, platform, account_handle, account_id,
               current_expires_at, status
          from social_account_registry
         where current_expires_at is not null
           and current_expires_at < now() + make_interval(hours => %s)
         order by current_expires_at asc
        """,
        (window_hours,),
    )


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)
