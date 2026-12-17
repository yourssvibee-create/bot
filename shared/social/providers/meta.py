"""Meta Graph API — Facebook Pages + Instagram Business.

Shared: META_APP_ID, META_APP_SECRET.
Per-bot: META_ACCESS_TOKEN (page or user LL token), META_PAGE_ID,
         META_IG_BUSINESS_ACCOUNT_ID.
"""
from __future__ import annotations

import time
from typing import Any

import httpx

from ..base import SocialProvider, PostResult, SocialError


class Meta(SocialProvider):
    platform_name = "meta"

    # ---- Facebook Page ----
    def post_to_fb(self, bot_id: str, *, message: str,
                   link: str | None = None, image_url: str | None = None,
                   **_: Any) -> PostResult:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token", "page_id")
        payload = {"message": message, "link": link, "image_url": image_url}

        def _impl():
            base = f"{self._cfg().api_base}/{self._cfg().api_version}"
            if image_url:
                url = f"{base}/{creds['page_id']}/photos"
                data = {"url": image_url, "caption": message,
                        "access_token": creds["access_token"]}
            else:
                url = f"{base}/{creds['page_id']}/feed"
                data = {"message": message, "access_token": creds["access_token"]}
                if link:
                    data["link"] = link
            with httpx.Client(timeout=60) as cx:
                r = cx.post(url, data=data)
            if r.status_code >= 400:
                raise SocialError(f"meta {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code,
                                  retryable=r.status_code >= 500)
            data_r = r.json()
            post_id = data_r.get("id") or data_r.get("post_id")
            return post_id, None, data_r

        return self._run_post(bot_id, "post_fb", payload, _impl,
                              account_id=creds.get("page_id"))

    # alias requested in spec
    def post_to_fb_page(self, *args, **kwargs):
        return self.post_to_fb(*args, **kwargs)

    # ---- Instagram Business (2-step: container -> publish) ----
    def post_to_ig(self, bot_id: str, *, image_url: str | None = None,
                   video_url: str | None = None, caption: str = "",
                   media_type: str | None = None, **_: Any) -> PostResult:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token", "ig_business_account_id")
        if not (image_url or video_url):
            raise SocialError("ig needs image_url or video_url", code="bad_input")
        payload = {"image_url": image_url, "video_url": video_url, "caption": caption}

        def _impl():
            base = f"{self._cfg().api_base}/{self._cfg().api_version}"
            ig_id = creds["ig_business_account_id"]
            tok = creds["access_token"]
            # step 1: create container
            body: dict[str, Any] = {"caption": caption, "access_token": tok}
            if video_url:
                body["video_url"] = video_url
                body["media_type"] = media_type or "REELS"
            else:
                body["image_url"] = image_url
            with httpx.Client(timeout=60) as cx:
                r = cx.post(f"{base}/{ig_id}/media", data=body)
            if r.status_code >= 400:
                raise SocialError(f"ig create {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code)
            container_id = r.json().get("id")
            if not container_id:
                raise SocialError("ig: no container id", code="bad_response")

            # step 2: poll (video needs processing)
            if video_url:
                for _ in range(20):
                    with httpx.Client(timeout=30) as cx:
                        s = cx.get(f"{base}/{container_id}",
                                   params={"fields": "status_code",
                                           "access_token": tok})
                    status = s.json().get("status_code")
                    if status == "FINISHED":
                        break
                    if status == "ERROR":
                        raise SocialError("ig container processing failed",
                                          code="processing_failed")
                    time.sleep(3)

            # step 3: publish
            with httpx.Client(timeout=60) as cx:
                r = cx.post(f"{base}/{ig_id}/media_publish",
                            data={"creation_id": container_id,
                                  "access_token": tok})
            if r.status_code >= 400:
                raise SocialError(f"ig publish {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code)
            pid = r.json().get("id")
            return pid, None, r.json()

        return self._run_post(bot_id, "post_ig", payload, _impl,
                              account_id=creds.get("ig_business_account_id"))

    # Top-level dispatch — picks IG vs FB by call-site; spec expects both.
    def post(self, bot_id: str, *, platform: str = "facebook", **kwargs) -> PostResult:
        if platform.lower() in ("ig", "instagram"):
            return self.post_to_ig(bot_id, **kwargs)
        return self.post_to_fb(bot_id, **kwargs)

    def refresh_token(self, bot_id: str) -> None:
        # Long-lived page tokens do not expire; user LL tokens refresh via
        # /oauth/access_token?grant_type=fb_exchange_token.
        shared = self._get_shared_creds()
        bot = self._get_bot_creds(bot_id)
        self._require(shared, "app_id", "app_secret")
        self._require(bot, "access_token")
        with httpx.Client(timeout=30) as cx:
            r = cx.get(
                f"{self._cfg().api_base}/{self._cfg().api_version}/oauth/access_token",
                params={
                    "grant_type": "fb_exchange_token",
                    "client_id": shared["app_id"],
                    "client_secret": shared["app_secret"],
                    "fb_exchange_token": bot["access_token"],
                },
            )
        if r.status_code != 200:
            raise SocialError(f"meta refresh: {r.status_code} {r.text[:200]}",
                              code="refresh_failed")
        return r.json()  # type: ignore[return-value]

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        creds = self._get_bot_creds(bot_id)
        self._require(creds, "access_token")
        with httpx.Client(timeout=30) as cx:
            r = cx.get(
                f"{self._cfg().api_base}/{self._cfg().api_version}/me",
                params={"access_token": creds["access_token"]},
            )
        return r.json()
