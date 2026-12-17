"""X / Twitter v2 API — OAuth 1.0a user context for posting.

Shared: X_API_KEY, X_API_SECRET.
Per-bot: X_ACCESS_TOKEN, X_ACCESS_SECRET.
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
import time
from typing import Any
from urllib.parse import quote

import httpx

from ..base import SocialProvider, PostResult, SocialError


def _pe(s: str) -> str:
    return quote(str(s), safe="")


def _oauth1_header(method: str, url: str, params: dict[str, str],
                   api_key: str, api_secret: str,
                   access_token: str, access_secret: str) -> str:
    oauth = {
        "oauth_consumer_key": api_key,
        "oauth_nonce": secrets.token_urlsafe(16),
        "oauth_signature_method": "HMAC-SHA1",
        "oauth_timestamp": str(int(time.time())),
        "oauth_token": access_token,
        "oauth_version": "1.0",
    }
    all_params = {**params, **oauth}
    pstr = "&".join(f"{_pe(k)}={_pe(v)}" for k, v in sorted(all_params.items()))
    base = f"{method.upper()}&{_pe(url)}&{_pe(pstr)}"
    key = f"{_pe(api_secret)}&{_pe(access_secret)}".encode()
    sig = base64.b64encode(hmac.new(key, base.encode(), hashlib.sha1).digest()).decode()
    oauth["oauth_signature"] = sig
    return "OAuth " + ", ".join(f'{_pe(k)}="{_pe(v)}"'
                                 for k, v in sorted(oauth.items()))


class X(SocialProvider):
    platform_name = "x"

    def post(self, bot_id: str, *, text: str, **_: Any) -> PostResult:
        creds = self._get_bot_creds(bot_id)
        shared = self._get_shared_creds()
        self._require(shared, "api_key", "api_secret")
        self._require(creds, "access_token", "access_secret")
        payload = {"text": text[:280]}

        def _impl():
            url = "https://api.twitter.com/2/tweets"
            auth = _oauth1_header(
                "POST", url, {},
                shared["api_key"], shared["api_secret"],
                creds["access_token"], creds["access_secret"],
            )
            with httpx.Client(timeout=30) as cx:
                r = cx.post(
                    url,
                    headers={"Authorization": auth, "Content-Type": "application/json"},
                    json={"text": text[:280]},
                )
            if r.status_code == 401:
                raise SocialError("unauthorized", code="unauthorized",
                                  status_code=401)
            if r.status_code not in (200, 201):
                raise SocialError(f"x {r.status_code}: {r.text[:200]}",
                                  code="http_error", status_code=r.status_code,
                                  retryable=r.status_code >= 500)
            data = r.json().get("data", {})
            tid = data.get("id")
            u = f"https://x.com/i/status/{tid}" if tid else None
            return tid, u, r.json()

        return self._run_post(bot_id, "tweet", payload, _impl)

    def refresh_token(self, bot_id: str) -> None:
        # OAuth 1.0a tokens don't expire; users must re-authorize if revoked.
        return None

    def get_account_info(self, bot_id: str) -> dict[str, Any]:
        creds = self._get_bot_creds(bot_id)
        shared = self._get_shared_creds()
        self._require(shared, "api_key", "api_secret")
        self._require(creds, "access_token", "access_secret")
        url = "https://api.twitter.com/2/users/me"
        auth = _oauth1_header("GET", url, {}, shared["api_key"], shared["api_secret"],
                               creds["access_token"], creds["access_secret"])
        with httpx.Client(timeout=30) as cx:
            r = cx.get(url, headers={"Authorization": auth})
        return r.json()
