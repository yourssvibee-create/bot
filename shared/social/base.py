"""SocialProvider contract + credential resolution."""
from __future__ import annotations

import abc
import os
import time
from dataclasses import dataclass, field
from typing import Any

from . import config as social_config
from . import db as social_db
from . import state as social_state


class SocialError(Exception):
    def __init__(self, message: str, *, code: str = "unknown",
                 retryable: bool = False, status_code: int | None = None):
        super().__init__(message)
        self.code = code
        self.retryable = retryable
        self.status_code = status_code


@dataclass
class PostResult:
    success: bool
    platform: str
    bot_id: str
    post_id: str | None = None
    account_id: str | None = None
    url: str | None = None
    error_code: str | None = None
    error_msg: str | None = None
    latency_ms: int = 0
    raw: dict[str, Any] = field(default_factory=dict)


def _mask(token: str | None) -> str:
    if not token:
        return "<none>"
    if len(token) <= 12:
        return "***"
    return f"{token[:8]}…{token[-4:]}"


# Keys that identify the *account* — always read from the bot's own env.
_ACCOUNT_KEYS = (
    "ACCESS_TOKEN", "REFRESH_TOKEN", "ACCESS_SECRET",
    "OPEN_ID", "PAGE_ID", "PAGE_ACCESS_TOKEN",
    "USERNAME", "PASSWORD", "EMAIL",
    "MEMBER_URN", "CHANNEL_ID", "IG_BUSINESS_ACCOUNT_ID",
    "BOARD_ID", "BOARD_MAP", "USER_AGENT",
    "EXPIRES_AT", "ACCOUNT_HANDLE",
)

# Keys that identify the *app* — read from /.env.pool (shared).
_APP_KEYS = (
    "CLIENT_ID", "CLIENT_KEY", "CLIENT_SECRET",
    "APP_ID", "APP_SECRET",
    "API_KEY", "API_SECRET",
    "CONSUMER_KEY", "CONSUMER_SECRET",
)


class SocialProvider(abc.ABC):
    platform_name: str = "override-me"

    # ----- public contract -----
    @abc.abstractmethod
    def post(self, bot_id: str, **kwargs) -> PostResult: ...

    @abc.abstractmethod
    def refresh_token(self, bot_id: str) -> None: ...

    @abc.abstractmethod
    def get_account_info(self, bot_id: str) -> dict[str, Any]: ...

    # ----- helpers available to subclasses -----
    def _cfg(self):
        return social_config.get(self.platform_name)

    def _get_shared_creds(self) -> dict[str, str]:
        """Read app-level secrets from the environment (populated from /.env.pool)."""
        platform = self.platform_name.upper()
        creds: dict[str, str] = {}
        for k in _APP_KEYS:
            # try PLATFORM_KEY, then plain KEY (e.g. META_APP_ID)
            v = os.environ.get(f"{platform}_{k}")
            if v:
                creds[k.lower()] = v
        return creds

    def _get_bot_creds(self, bot_id: str) -> dict[str, str]:
        """Read per-account tokens from the bot's env context.

        Resolution order per key:
          1. BOT{N}_{PLATFORM}_{KEY}   — explicit prefix (e.g. BOT2_TIKTOK_ACCESS_TOKEN)
          2. {PLATFORM}_{KEY}          — plain (bot's own .env already loaded)
        """
        platform = self.platform_name.upper()
        n = bot_id.upper().removeprefix("BOT")
        creds: dict[str, str] = {}
        for k in _ACCOUNT_KEYS:
            v = os.environ.get(f"BOT{n}_{platform}_{k}")
            if not v:
                v = os.environ.get(f"{platform}_{k}")
            if v:
                creds[k.lower()] = v
        return creds

    def _require(self, creds: dict[str, str], *keys: str) -> None:
        missing = [k for k in keys if not creds.get(k)]
        if missing:
            raise SocialError(
                f"{self.platform_name}: missing creds {missing} for this bot",
                code="missing_creds",
            )

    def _check_rate_limit(self, bot_id: str) -> None:
        cfg = self._cfg()
        ok, reason = social_state.can_request(bot_id, self.platform_name, rpm=cfg.requests_per_minute)
        if not ok:
            raise SocialError(f"rate limited: {reason}", code="rate_limited", retryable=True)
        ok, reason = social_state.can_post(bot_id, self.platform_name, daily_cap=cfg.posts_per_day)
        if not ok:
            raise SocialError(f"daily cap: {reason}", code="daily_cap", retryable=False)

    # ----- post orchestration shell -----
    def _run_post(self, bot_id: str, action: str, payload: dict[str, Any],
                  impl, account_id: str | None = None) -> PostResult:
        t0 = time.monotonic()
        try:
            self._check_rate_limit(bot_id)
            social_state.record_request(bot_id, self.platform_name)
            post_id, url, raw = impl()
            social_state.record_post(bot_id, self.platform_name)
            social_state.record_success(bot_id, self.platform_name)
            latency = int((time.monotonic() - t0) * 1000)
            result = PostResult(
                success=True, platform=self.platform_name, bot_id=bot_id,
                post_id=post_id, account_id=account_id, url=url,
                latency_ms=latency, raw=raw,
            )
            social_db.log_post(
                bot_id=bot_id, platform=self.platform_name, account_id=account_id,
                action=action, post_id=post_id, success=True,
                error_code=None, error_msg=None, latency_ms=latency, payload=payload,
            )
            social_db.mark_post_success(bot_id, self.platform_name)
            return result
        except SocialError as e:
            social_state.record_failure(bot_id, self.platform_name)
            latency = int((time.monotonic() - t0) * 1000)
            social_db.log_post(
                bot_id=bot_id, platform=self.platform_name, account_id=account_id,
                action=action, post_id=None, success=False,
                error_code=e.code, error_msg=str(e)[:500],
                latency_ms=latency, payload=payload,
            )
            return PostResult(
                success=False, platform=self.platform_name, bot_id=bot_id,
                error_code=e.code, error_msg=str(e), latency_ms=latency,
                account_id=account_id,
            )
        except Exception as e:
            social_state.record_failure(bot_id, self.platform_name)
            latency = int((time.monotonic() - t0) * 1000)
            social_db.log_post(
                bot_id=bot_id, platform=self.platform_name, account_id=account_id,
                action=action, post_id=None, success=False,
                error_code="exception", error_msg=f"{type(e).__name__}: {e}"[:500],
                latency_ms=latency, payload=payload,
            )
            return PostResult(
                success=False, platform=self.platform_name, bot_id=bot_id,
                error_code="exception", error_msg=f"{type(e).__name__}: {e}",
                latency_ms=latency, account_id=account_id,
            )
