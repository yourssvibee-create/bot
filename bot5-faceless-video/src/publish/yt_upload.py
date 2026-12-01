"""YouTube Data API v3 uploader.

Each niche has its own OAuth client (refresh_token-based). The publisher
gates on `BOT5_POSTING_LIVE`; when false it logs the intended request
and marks the upload 'approved' (dry).
"""
from __future__ import annotations

from pathlib import Path

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot5.publish.yt")


def _creds(niche_slug: str):
    """Build Credentials from BOT5_YT_<SLUG>_* env."""
    from google.oauth2.credentials import Credentials  # heavy import
    from shared.config import get

    slug = niche_slug.upper()
    return Credentials(
        token=None,
        refresh_token=get(f"BOT5_YT_{slug}_REFRESH_TOKEN"),
        token_uri="https://oauth2.googleapis.com/token",
        client_id=get(f"BOT5_YT_{slug}_CLIENT_ID"),
        client_secret=get(f"BOT5_YT_{slug}_CLIENT_SECRET"),
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )


def _service(niche_slug: str):
    from googleapiclient.discovery import build  # heavy import

    return build("youtube", "v3", credentials=_creds(niche_slug), cache_discovery=False)


def publish_by_upload_id(upload_id: str) -> str:
    """Upload the render tied to bot5_uploads.id. Returns YouTube video id."""
    row = fetch_one(
        """
        SELECT u.id, u.platform, r.path AS render_path, r.id AS render_id,
               s.body AS script_body, t.title AS topic_title, n.slug AS niche_slug
        FROM bot5_uploads u
        JOIN bot5_renders r ON r.id = u.render_id
        JOIN bot5_scripts s ON s.id = r.script_id
        JOIN bot5_topics  t ON t.id = s.topic_id
        JOIN bot5_niches  n ON n.id = t.niche_id
        WHERE u.id = %s
        """,
        (upload_id,),
    )
    if not row:
        raise ValueError(f"upload {upload_id} not found")
    if row["platform"] != "youtube":
        raise ValueError(f"yt_upload called for non-yt platform: {row['platform']}")
    if not _cfg.posting_live_enabled():
        log.info("[DRY] would upload %s to YT niche=%s", row["render_path"], row["niche_slug"])
        execute("UPDATE bot5_uploads SET status = 'approved' WHERE id = %s", (upload_id,))
        return "DRY_RUN"

    from googleapiclient.http import MediaFileUpload

    svc = _service(row["niche_slug"])
    body = {
        "snippet": {
            "title": row["topic_title"][:95],
            "description": row["script_body"][:4800],
            "categoryId": "22",
            "tags": [row["niche_slug"]],
        },
        "status": {"privacyStatus": "public"},
    }
    media = MediaFileUpload(str(Path(row["render_path"])), chunksize=-1, resumable=True)
    req = svc.videos().insert(part="snippet,status", body=body, media_body=media)
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    video_id = resp["id"]
    url = f"https://youtu.be/{video_id}"
    execute(
        "UPDATE bot5_uploads SET status = 'uploaded', external_id = %s, url = %s, uploaded_at = NOW() WHERE id = %s",
        (video_id, url, upload_id),
    )
    log.info("youtube upload ok: %s", url)
    return video_id
