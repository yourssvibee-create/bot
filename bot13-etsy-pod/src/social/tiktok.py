"""TikTok Content Posting API. Requires video URL (hosted) + caption."""
from __future__ import annotations

import os
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

API = "https://open.tiktokapis.com/v2"


def _token() -> str: return os.environ["BOT13_TIKTOK_ACCESS_TOKEN"]


@retry(stop=stop_after_attempt(3), wait=wait_exponential(2, 4, 30))
def post_video(video_url: str, caption: str) -> dict[str, Any]:
    with httpx.Client(timeout=60.0, headers={"Authorization": f"Bearer {_token()}"}) as c:
        r = c.post(f"{API}/post/publish/video/init/", json={
            "post_info": {
                "title": caption[:150],
                "privacy_level": "PUBLIC_TO_EVERYONE",
                "disable_duet": False, "disable_comment": False, "disable_stitch": False,
            },
            "source_info": {"source": "PULL_FROM_URL", "video_url": video_url},
        })
        r.raise_for_status()
        return r.json()
