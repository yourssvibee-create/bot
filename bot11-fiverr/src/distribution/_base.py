"""Common shapes for distribution: the Attempt + PostResult records and
the triple-fallback runner. Each platform module exposes a `post()` that
calls `run_fallback(account_id, content, media, chain=[primary,secondary,tertiary])`.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable, Optional
from uuid import UUID

from shared.db import execute, fetch_one
from shared.logging import get_logger
from shared.resilience import rate_limiter
from shared.resilience.error_classifier import ErrorClass, classify

log = get_logger("bot11.distribution")

ClientFn = Callable[[dict[str, Any]], dict[str, Any]]
# A client fn takes {account, content, media, device_profile, proxy}
# and returns {ok: bool, url?: str, raw?: Any, error?: str}


@dataclass
class PostResult:
    ok: bool
    url: Optional[str] = None
    attempted_clients: list[str] = field(default_factory=list)
    final_client: Optional[str] = None
    fallback_attempts: int = 0
    error: Optional[str] = None
    raw: Optional[Any] = None


def run_fallback(
    *,
    platform: str,
    account_id: UUID | str,
    content: str,
    media: list[str],
    chain: list[tuple[str, ClientFn]],
    gig_id: Optional[UUID | str] = None,
) -> PostResult:
    allowed, used = rate_limiter.can_post(str(account_id), platform)
    if not allowed:
        return PostResult(ok=False, error=f"rate_limited (used {used} today)", attempted_clients=["(skipped)"])

    acct = fetch_one(
        "SELECT id, username, device_fingerprint, proxy_assigned FROM bot11_accounts WHERE id = %s",
        (str(account_id),),
    )
    if not acct:
        return PostResult(ok=False, error="account not found")

    attempted: list[str] = []
    last_error: Optional[str] = None
    last_raw: Any = None

    for label, fn in chain:
        attempted.append(label)
        try:
            out = fn({
                "account": acct,
                "content": content,
                "media": media,
                "device_profile": acct["device_fingerprint"] or {},
                "proxy": acct["proxy_assigned"],
            })
            if out.get("ok"):
                url = out.get("url")
                _record_post(platform, account_id, gig_id, content, media, url, attempted, "posted", len(attempted) - 1, None)
                rate_limiter.record_post(str(account_id))
                return PostResult(ok=True, url=url, attempted_clients=attempted, final_client=label, fallback_attempts=len(attempted) - 1, raw=out.get("raw"))
            last_error = out.get("error", "non-ok result")
            last_raw = out.get("raw")
        except Exception as e:
            last_error = f"{type(e).__name__}: {e}"
            kind = classify(e)
            log.warning("dispatch.exc platform=%s client=%s kind=%s err=%s", platform, label, kind, e)
            if kind in (ErrorClass.PERM_BAN, ErrorClass.TEMP_BAN):
                # Record and abort chain — no sense trying other clients.
                _record_post(platform, account_id, gig_id, content, media, None, attempted, "failed", len(attempted) - 1, f"{kind.value}: {last_error}")
                return PostResult(ok=False, attempted_clients=attempted, fallback_attempts=len(attempted) - 1, error=f"{kind.value}: {last_error}", raw=last_raw)

    # All clients exhausted. LinkedIn + whatever else configured can route to human.
    final_status = "human_queue" if platform == "linkedin" else "failed"
    _record_post(platform, account_id, gig_id, content, media, None, attempted, final_status, len(attempted) - 1, last_error)
    return PostResult(ok=False, attempted_clients=attempted, fallback_attempts=len(attempted) - 1, error=last_error, raw=last_raw)


def _record_post(platform: str, account_id, gig_id, content: str, media: list[str], url: Optional[str], attempted: list[str], status: str, fallback_attempts: int, error: Optional[str]) -> None:
    execute(
        """
        INSERT INTO bot11_posts
          (account_id, gig_id, platform, content, media_urls, posted_at, post_url,
           status, fallback_attempts, error_log)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """,
        (
            str(account_id),
            str(gig_id) if gig_id else None,
            platform,
            content[:5000],
            media or None,
            datetime.now(timezone.utc) if status == "posted" else None,
            url,
            status,
            fallback_attempts,
            (f"chain={','.join(attempted)}; err={error}") if error else None,
        ),
    )
