"""TikTok Content Posting API (v2).

Flow: creator_info_query -> PULL_FROM_URL init -> poll status.
Shared app: TIKTOK_CLIENT_KEY/SECRET.
Per-bot: TIKTOK_ACCESS_TOKEN, TIKTOK_REFRESH_TOKEN, TIKTOK_OPEN_ID.
"""
from __future__ import annotations

import time
from typing import Any

import httpx

from ..base import SocialProvider, PostResult, SocialError


class TikTok(SocialProvider):
    platform_name = "tiktok"

    def post(
        self,
        bot_id: str,
        *,
        video_url: str,
        caption: str = "",
        privacy_level: str = "PUBLIC_TO_EVERYONE",
        is_ai_generated: bool = False,
        disable_comment: bool = False,
        disable_duet: bool = False,
        disable_stitch: bool = False,
        **_: Any,
    ) -> PostResult:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token")
        payload = {
            "video_url": video_url, "caption": caption,
            "privacy_level": privacy_level, "is_ai_generated": is_ai_generated,
        }

        def _impl():
            headers = {
                "Authorization": f"Bearer {creds['access_token']}",
                "Content-Type": "application/json; charset=UTF-8",
            }
            body = {
                "post_info": {
                    "title": caption[:2200],
                    "privacy_level": privacy_level,
                    "disable_comment": disable_comment,
                    "disable_duet": disable_duet,
                    "disable_stitch": disable_stitch,
                    "is_aigc": is_ai_generated,
                },
                "source_info": {"source": "PULL_FROM_URL", "video_url": video_url},
            }
            with httpx.Client(timeout=60) as cx:
                r = cx.post(
                    f"{self._cfg().api_base}/{self._cfg().api_version}/post/publish/video/init/",
                    headers=headers, json=body,
                )
            if r.status_code == 401:
                raise SocialError("unauthorized", code="unauthorized",
                                  status_code=401, retryable=True)
            if r.status_code >= 400:
                raise SocialError(f"tiktok {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code,
                                  retryable=r.status_code >= 500)
            data = r.json().get("data", {})
            publish_id = data.get("publish_id")
            return publish_id, None, r.json()

        return self._run_post(bot_id, "post_video", payload, _impl,
                              account_id=creds.get("open_id"))

    def refresh_token(self, bot_id: str) -> None:
        shared = self._get_shared_creds()
        bot = self._get_bot_creds(bot_id)
        self._require(shared, "client_key", "client_secret")
        self._require(bot, "refresh_token")
        with httpx.Client(timeout=30) as cx:
            r = cx.post(
                "https://open.tiktokapis.com/v2/oauth/token/",
                data={
                    "client_key": shared["client_key"],
                    "client_secret": shared["client_secret"],
                    "grant_type": "refresh_token",
                    "refresh_token": bot["refresh_token"],
                },
            )
        if r.status_code != 200:
            raise SocialError(f"tiktok refresh: {r.status_code} {r.text[:200]}",
                              code="refresh_failed")
        data = r.json()
        # Caller is responsible for persisting the new access/refresh tokens.
        return data  # type: ignore[return-value]

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token")
        with httpx.Client(timeout=30) as cx:
            r = cx.get(
                f"{self._cfg().api_base}/{self._cfg().api_version}/user/info/",
                params={"fields": "open_id,union_id,display_name,avatar_url"},
                headers={"Authorization": f"Bearer {creds['access_token']}"},
            )
        return r.json()
