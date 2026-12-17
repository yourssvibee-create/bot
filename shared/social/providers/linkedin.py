"""LinkedIn /rest/posts (Versioned API).

Shared: LINKEDIN_CLIENT_ID, LINKEDIN_CLIENT_SECRET.
Per-bot: LINKEDIN_ACCESS_TOKEN, LINKEDIN_MEMBER_URN (urn:li:person:xxx or
         urn:li:organization:xxx when Community Management access is granted).
"""
from __future__ import annotations

from typing import Any

import httpx

from ..base import SocialProvider, PostResult, SocialError


class LinkedIn(SocialProvider):
    platform_name = "linkedin"

    def post(
        self,
        bot_id: str,
        *,
        text: str,
        visibility: str = "PUBLIC",
        article_url: str | None = None,
        article_title: str | None = None,
        **_: Any,
    ) -> PostResult:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token", "member_urn")
        payload = {"text": text, "visibility": visibility, "article_url": article_url}

        def _impl():
            body: dict[str, Any] = {
                "author": creds["member_urn"],
                "commentary": text,
                "visibility": visibility,
                "distribution": {
                    "feedDistribution": "MAIN_FEED",
                    "targetEntities": [],
                    "thirdPartyDistributionChannels": [],
                },
                "lifecycleState": "PUBLISHED",
                "isReshareDisabledByAuthor": False,
            }
            if article_url:
                body["content"] = {
                    "article": {
                        "source": article_url,
                        "title": article_title or "",
                    }
                }
            with httpx.Client(timeout=60) as cx:
                r = cx.post(
                    f"{self._cfg().api_base}/rest/posts",
                    headers={
                        "Authorization": f"Bearer {creds['access_token']}",
                        "LinkedIn-Version": self._cfg().api_version,
                        "X-Restli-Protocol-Version": "2.0.0",
                        "Content-Type": "application/json",
                    },
                    json=body,
                )
            if r.status_code == 401:
                raise SocialError("unauthorized", code="unauthorized",
                                  status_code=401, retryable=True)
            if r.status_code not in (200, 201):
                raise SocialError(f"linkedin {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code,
                                  retryable=r.status_code >= 500)
            post_urn = r.headers.get("x-restli-id") or r.headers.get("x-linkedin-id")
            try:
                data = r.json()
            except Exception:
                data = {}
            return post_urn, None, data

        return self._run_post(bot_id, "post", payload, _impl,
                              account_id=creds.get("member_urn"))

    def refresh_token(self, bot_id: str) -> None:
        # LinkedIn LL user tokens (60d) are refreshed via refresh_token when
        # granted; headless login fallback lives in token_refresh/linkedin_refresh.py
        shared = self._get_shared_creds()
        bot = self._get_bot_creds(bot_id)
        self._require(shared, "client_id", "client_secret")
        if not bot.get("refresh_token"):
            raise SocialError("no refresh_token — use headless login fallback",
                              code="no_refresh_token")
        with httpx.Client(timeout=30) as cx:
            r = cx.post(
                "https://www.linkedin.com/oauth/v2/accessToken",
                data={
                    "grant_type": "refresh_token",
                    "refresh_token": bot["refresh_token"],
                    "client_id": shared["client_id"],
                    "client_secret": shared["client_secret"],
                },
            )
        if r.status_code != 200:
            raise SocialError(f"linkedin refresh: {r.status_code} {r.text[:200]}",
                              code="refresh_failed")
        return r.json()  # type: ignore[return-value]

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token")
        with httpx.Client(timeout=30) as cx:
            r = cx.get(
                f"{self._cfg().api_base}/v2/userinfo",
                headers={"Authorization": f"Bearer {creds['access_token']}"},
            )
        return r.json()
