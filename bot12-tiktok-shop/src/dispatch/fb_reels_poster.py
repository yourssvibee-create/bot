"""Facebook Reels poster — Graph API resumable upload."""
from __future__ import annotations

import json
import os
from typing import Any

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot12.dispatch.fb")


def post(*, account_handle: str, video_path: str, caption: str) -> tuple[str, str]:
    tokens = _load_tokens()
    tok = tokens.get(account_handle)
    if not tok or is_placeholder(tok.get("page_access_token", "")):
        raise RuntimeError(f"no FB page token for {account_handle}")
    page_id = tok["page_id"]
    page_token = tok["page_access_token"]
    file_size = os.path.getsize(video_path)
    start = httpx.post(
        f"https://graph.facebook.com/v18.0/{page_id}/video_reels",
        data={"upload_phase": "start", "access_token": page_token},
        timeout=30,
    )
    start.raise_for_status()
    video_id = start.json()["video_id"]
    upload_url = start.json()["upload_url"]
    with open(video_path, "rb") as fh:
        up = httpx.post(
            upload_url,
            headers={
                "Authorization": f"OAuth {page_token}",
                "offset": "0",
                "file_size": str(file_size),
            },
            content=fh.read(),
            timeout=600,
        )
    up.raise_for_status()
    finish = httpx.post(
        f"https://graph.facebook.com/v18.0/{page_id}/video_reels",
        data={
            "upload_phase": "finish",
            "video_id": video_id,
            "video_state": "PUBLISHED",
            "description": caption,
            "access_token": page_token,
        },
        timeout=60,
    )
    finish.raise_for_status()
    return video_id, f"https://www.facebook.com/reel/{video_id}"


def _load_tokens() -> dict[str, Any]:
    raw = get("BOT12_FB_PAGE_TOKENS_JSON")
    if is_placeholder(raw) or not raw:
        return {}
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {}
