"""X / Twitter — API path removed Dec 18, 2026 (cost decision).

The OAuth 1.0a + v2 /tweets code was retired. Posting to X now runs through
each bot's Playwright adapter (see `bot2-social-factory/src/playwright_adapters/x.py`).

This module keeps the `X` class and a module-level singleton so existing
imports (e.g. `from shared.social.providers import x`) don't break, but every
method either raises `SocialError("x_api_disabled", …)` or returns a sentinel.
"""
from __future__ import annotations

from typing import Any

from ..base import SocialProvider, PostResult, SocialError


_API_DISABLED_MSG = (
    "X API path was removed Dec 18, 2026 (cost decision). "
    "Use the Playwright adapter in the posting bot (e.g. "
    "bot2-social-factory/src/playwright_adapters/x.py) instead."
)


class X(SocialProvider):
    name = "x"

    @staticmethod
    def is_api_mode_enabled() -> bool:
        # Hard-disabled: no re-enable flag. If the API path is ever brought
        # back, restore the previous implementation and flip this to True.
        return False

    def post(self, *, bot_id: str, text: str, **kwargs: Any) -> PostResult:
        raise SocialError(
            _API_DISABLED_MSG, code="x_api_disabled", status_code=410,
            retryable=False,
        )

    def refresh_token(self, bot_id: str) -> None:
        return None

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        raise SocialError(
            _API_DISABLED_MSG, code="x_api_disabled", status_code=410,
            retryable=False,
        )
