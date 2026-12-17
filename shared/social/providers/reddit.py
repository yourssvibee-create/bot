"""Reddit API (OAuth2 script app).

Shared: REDDIT_CLIENT_ID, REDDIT_CLIENT_SECRET.
Per-bot: REDDIT_USERNAME, REDDIT_PASSWORD, REDDIT_USER_AGENT,
         REDDIT_REFRESH_TOKEN (optional — otherwise script-auth is used).
"""
from __future__ import annotations

from typing import Any

import httpx

from ..base import SocialProvider, PostResult, SocialError


class Reddit(SocialProvider):
    platform_name = "reddit"

    def _bearer(self, bot_id: str) -> tuple[str, str]:
        shared = self._get_shared_creds()
        creds = self._get_bot_creds(bot_id)
        self._require(shared, "client_id", "client_secret")
        self._require(creds, "username", "password")
        ua = creds.get("user_agent") or f"ominvo/{bot_id} by u/{creds['username']}"
        with httpx.Client(timeout=30) as cx:
            r = cx.post(
                "https://www.reddit.com/api/v1/access_token",
                auth=(shared["client_id"], shared["client_secret"]),
                data={"grant_type": "password",
                      "username": creds["username"],
                      "password": creds["password"]},
                headers={"User-Agent": ua},
            )
        if r.status_code != 200:
            raise SocialError(f"reddit auth: {r.status_code} {r.text[:200]}",
                              code="auth_failed", status_code=r.status_code)
        return r.json()["access_token"], ua

    def post(
        self,
        bot_id: str,
        *,
        subreddit: str,
        title: str,
        text: str | None = None,
        url: str | None = None,
        flair_id: str | None = None,
        nsfw: bool = False,
        spoiler: bool = False,
        **_: Any,
    ) -> PostResult:
        payload = {"subreddit": subreddit, "title": title,
                   "text": text, "url": url}

        def _impl():
            token, ua = self._bearer(bot_id)
            kind = "self" if text is not None else "link"
            data = {
                "sr": subreddit,
                "title": title[:300],
                "kind": kind,
                "api_type": "json",
                "nsfw": "true" if nsfw else "false",
                "spoiler": "true" if spoiler else "false",
            }
            if kind == "self":
                data["text"] = text or ""
            else:
                if not url:
                    raise SocialError("reddit link post needs url", code="bad_input")
                data["url"] = url
            if flair_id:
                data["flair_id"] = flair_id
            with httpx.Client(timeout=30) as cx:
                r = cx.post(
                    "https://oauth.reddit.com/api/submit",
                    headers={"Authorization": f"bearer {token}",
                             "User-Agent": ua},
                    data=data,
                )
            if r.status_code >= 400:
                raise SocialError(f"reddit {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code,
                                  retryable=r.status_code >= 500)
            body = r.json()
            errors = body.get("json", {}).get("errors") or []
            if errors:
                raise SocialError(f"reddit: {errors}", code="api_error")
            d = body.get("json", {}).get("data", {})
            name = d.get("name") or d.get("id")
            link = d.get("url")
            return name, link, body

        return self._run_post(bot_id, "submit", payload, _impl,
                              account_id=self._get_bot_creds(bot_id).get("username"))

    def refresh_token(self, bot_id: str) -> None:
        # Script apps re-auth on every call; nothing to refresh.
        return None

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        token, ua = self._bearer(bot_id)
        with httpx.Client(timeout=30) as cx:
            r = cx.get(
                "https://oauth.reddit.com/api/v1/me",
                headers={"Authorization": f"bearer {token}", "User-Agent": ua},
            )
        return r.json()
