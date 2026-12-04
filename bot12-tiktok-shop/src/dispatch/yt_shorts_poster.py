"""YouTube Shorts poster — prefers YouTube Data API v3 upload."""
from __future__ import annotations

import json
import os
from typing import Any

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot12.dispatch.yt")


def post(*, account_handle: str, video_path: str, caption: str) -> tuple[str, str]:
    tokens = _load_tokens()
    token_entry = tokens.get(account_handle)
    if not token_entry or is_placeholder(token_entry.get("refresh_token", "")):
        raise RuntimeError(f"no YT refresh token for {account_handle}")
    access = _refresh(token_entry)
    return _upload(access_token=access, video_path=video_path, title=caption.splitlines()[0][:100], description=caption)


def _load_tokens() -> dict[str, Any]:
    raw = get("BOT12_YT_CHANNEL_TOKENS_JSON")
    if is_placeholder(raw) or not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}


def _refresh(entry: dict[str, Any]) -> str:
    r = httpx.post(
        "https://oauth2.googleapis.com/token",
        data={
            "grant_type": "refresh_token",
            "refresh_token": entry["refresh_token"],
            "client_id": entry["client_id"],
            "client_secret": entry["client_secret"],
        },
        timeout=30,
    )
    r.raise_for_status()
    return r.json()["access_token"]


def _upload(*, access_token: str, video_path: str, title: str, description: str) -> tuple[str, str]:
    metadata = {
        "snippet": {"title": title, "description": description, "categoryId": "22"},
        "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False},
    }
    with open(video_path, "rb") as fh:
        body = fh.read()
    boundary = "----bot12yt"
    payload = (
        f"--{boundary}\r\nContent-Type: application/json; charset=UTF-8\r\n\r\n"
        f"{json.dumps(metadata)}\r\n"
        f"--{boundary}\r\nContent-Type: video/*\r\n\r\n"
    ).encode("utf-8") + body + f"\r\n--{boundary}--\r\n".encode("utf-8")
    r = httpx.post(
        "https://www.googleapis.com/upload/youtube/v3/videos?part=snippet,status&uploadType=multipart",
        headers={
            "Authorization": f"Bearer {access_token}",
            "Content-Type": f"multipart/related; boundary={boundary}",
        },
        content=payload,
        timeout=600,
    )
    r.raise_for_status()
    vid = r.json().get("id")
    return vid or "", f"https://www.youtube.com/shorts/{vid}" if vid else ""
