"""Pinterest API v5.

Shared: PINTEREST_APP_ID, PINTEREST_APP_SECRET.
Per-bot: PINTEREST_ACCESS_TOKEN, PINTEREST_REFRESH_TOKEN, PINTEREST_BOARD_MAP.
"""
from __future__ import annotations

from typing import Any

import httpx

from ..base import SocialProvider, PostResult, SocialError


class Pinterest(SocialProvider):
    platform_name = "pinterest"

    def post(self, bot_id: str, **kwargs) -> PostResult:
        return self.create_pin(bot_id, **kwargs)

    def create_pin(
        self,
        bot_id: str,
        *,
        board_id: str,
        image_url: str,
        title: str = "",
        description: str = "",
        link: str | None = None,
        alt_text: str | None = None,
        **_: Any,
    ) -> PostResult:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token")
        payload = {"board_id": board_id, "image_url": image_url,
                   "title": title, "link": link}

        def _impl():
            body: dict[str, Any] = {
                "board_id": board_id,
                "title": title[:100],
                "description": description[:500],
                "media_source": {
                    "source_type": "image_url",
                    "url": image_url,
                },
            }
            if link:
                body["link"] = link
            if alt_text:
                body["alt_text"] = alt_text[:500]
            with httpx.Client(timeout=60) as cx:
                r = cx.post(
                    f"{self._cfg().api_base}/{self._cfg().api_version}/pins",
                    headers={"Authorization": f"Bearer {creds['access_token']}",
                             "Content-Type": "application/json"},
                    json=body,
                )
            if r.status_code == 401:
                raise SocialError("unauthorized", code="unauthorized",
                                  status_code=401, retryable=True)
            if r.status_code >= 400:
                raise SocialError(f"pinterest {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code,
                                  retryable=r.status_code >= 500)
            data = r.json()
            pid = data.get("id")
            url = f"https://pinterest.com/pin/{pid}" if pid else None
            return pid, url, data

        return self._run_post(bot_id, "create_pin", payload, _impl)

    def refresh_token(self, bot_id: str) -> None:
        import base64
        shared = self._get_shared_creds()
        bot = self._get_bot_creds(bot_id)
        self._require(shared, "app_id", "app_secret")
        self._require(bot, "refresh_token")
        auth = base64.b64encode(
            f"{shared['app_id']}:{shared['app_secret']}".encode()
        ).decode()
        with httpx.Client(timeout=30) as cx:
            r = cx.post(
                f"{self._cfg().api_base}/{self._cfg().api_version}/oauth/token",
                headers={"Authorization": f"Basic {auth}",
                         "Content-Type": "application/x-www-form-urlencoded"},
                data={"grant_type": "refresh_token",
                      "refresh_token": bot["refresh_token"]},
            )
        if r.status_code != 200:
            raise SocialError(f"pinterest refresh: {r.status_code} {r.text[:200]}",
                              code="refresh_failed")
        return r.json()  # type: ignore[return-value]

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token")
        with httpx.Client(timeout=30) as cx:
            r = cx.get(
                f"{self._cfg().api_base}/{self._cfg().api_version}/user_account",
                headers={"Authorization": f"Bearer {creds['access_token']}"},
            )
        return r.json()
