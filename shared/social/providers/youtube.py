"""YouTube Data API v3 — resumable video upload.

Shared: YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET.
Per-bot: YOUTUBE_REFRESH_TOKEN, YOUTUBE_CHANNEL_ID.
"""
from __future__ import annotations

import json
import os
from typing import Any

import httpx

from ..base import SocialProvider, PostResult, SocialError


class YouTube(SocialProvider):
    platform_name = "youtube"

    def post(
        self,
        bot_id: str,
        *,
        video_path: str,
        title: str,
        description: str = "",
        tags: list[str] | None = None,
        privacy_status: str = "public",
        category_id: str = "22",
        made_for_kids: bool = False,
        **_: Any,
    ) -> PostResult:
        creds = self._get_bot_creds(bot_id)
        shared = self._get_shared_creds()
        self._require(creds, "refresh_token")
        self._require(shared, "client_id", "client_secret")
        payload = {"title": title, "privacy_status": privacy_status}

        def _impl():
            access_token = self._exchange_refresh(
                shared["client_id"], shared["client_secret"], creds["refresh_token"]
            )
            metadata = {
                "snippet": {
                    "title": title[:100],
                    "description": description[:5000],
                    "tags": (tags or [])[:500],
                    "categoryId": category_id,
                },
                "status": {
                    "privacyStatus": privacy_status,
                    "selfDeclaredMadeForKids": made_for_kids,
                },
            }
            size = os.path.getsize(video_path)
            # 1) start resumable session
            with httpx.Client(timeout=60) as cx:
                r = cx.post(
                    "https://www.googleapis.com/upload/youtube/v3/videos"
                    "?uploadType=resumable&part=snippet,status",
                    headers={
                        "Authorization": f"Bearer {access_token}",
                        "Content-Type": "application/json; charset=UTF-8",
                        "X-Upload-Content-Length": str(size),
                        "X-Upload-Content-Type": "video/*",
                    },
                    content=json.dumps(metadata),
                )
            if r.status_code != 200:
                raise SocialError(f"yt init {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code)
            upload_url = r.headers.get("location")
            if not upload_url:
                raise SocialError("yt: no resumable location", code="bad_response")
            # 2) upload bytes
            with open(video_path, "rb") as f, httpx.Client(timeout=None) as cx:
                r2 = cx.put(upload_url, content=f.read(),
                            headers={"Content-Type": "video/*"})
            if r2.status_code not in (200, 201):
                raise SocialError(f"yt upload {r2.status_code}: {r2.text[:200]}",
                                  code="http_error", status_code=r2.status_code)
            data = r2.json()
            vid = data.get("id")
            url = f"https://youtube.com/watch?v={vid}" if vid else None
            return vid, url, data

        return self._run_post(bot_id, "upload_video", payload, _impl,
                              account_id=creds.get("channel_id"))

    def _exchange_refresh(self, client_id: str, client_secret: str,
                          refresh_token: str) -> str:
        with httpx.Client(timeout=30) as cx:
            r = cx.post(
                "https://oauth2.googleapis.com/token",
                data={
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "refresh_token": refresh_token,
                    "grant_type": "refresh_token",
                },
            )
        if r.status_code != 200:
            raise SocialError(f"yt refresh: {r.status_code} {r.text[:200]}",
                              code="refresh_failed")
        return r.json()["access_token"]

    def refresh_token(self, bot_id: str) -> None:
        shared = self._get_shared_creds()
        creds = self._get_bot_creds(bot_id)
        self._require(shared, "client_id", "client_secret")
        self._require(creds, "refresh_token")
        self._exchange_refresh(shared["client_id"], shared["client_secret"],
                               creds["refresh_token"])

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        shared = self._get_shared_creds()
        creds = self._get_bot_creds(bot_id)
        access_token = self._exchange_refresh(
            shared["client_id"], shared["client_secret"], creds["refresh_token"]
        )
        with httpx.Client(timeout=30) as cx:
            r = cx.get(
                "https://www.googleapis.com/youtube/v3/channels",
                params={"part": "snippet,statistics", "mine": "true"},
                headers={"Authorization": f"Bearer {access_token}"},
            )
        return r.json()
