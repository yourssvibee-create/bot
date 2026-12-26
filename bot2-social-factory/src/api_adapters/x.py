"""X (Twitter) API adapter — DISABLED Dec 18, 2026 (cost decision).

The OAuth 1.0a + v2 /tweets implementation was removed. Posts to X run
through the Playwright adapter in `bot2-social-factory/src/playwright_adapters/x.py`.
This stub stays so the API_REGISTRY entry keeps working; the router sees
APINotRegisteredError on login() and falls back to Playwright as it already
does for every other API-less platform.
"""
from __future__ import annotations

from ..base_adapter import BasePlatformAdapter, PostContent, PostResult
from ._api_stub import APINotRegisteredError, UnregisteredAPIAdapter


class XAPIAdapter(UnregisteredAPIAdapter):
    """Permanently disabled. See module docstring."""
    platform = "x"
    method = "api"

    async def login(self) -> None:
        raise APINotRegisteredError(
            "X API path removed Dec 18, 2026. Posting uses Playwright."
        )

    async def post(self, content: PostContent) -> PostResult:
        raise APINotRegisteredError(
            "X API path removed Dec 18, 2026. Posting uses Playwright."
        )
