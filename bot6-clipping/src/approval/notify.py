"""Send a clip to Telegram with 4 inline buttons: A / B / C / Reject.

callback_data format:
    b6:<action>:<clip_id>[:<variant>]

    b6:approve:<clip_id>:a       pick hook A, send to publish queue
    b6:approve:<clip_id>:b
    b6:approve:<clip_id>:c
    b6:reject:<clip_id>          sink to bot6_rejected

We send the VIDEO itself (ffmpeg output is already <50 MB in most cases
for a 60-90s 1080x1920 clip at crf 23), then a follow-up text message
with the metadata + inline keyboard. Doing it that way keeps the video
caption short and leaves the whole hook text for the keyboard buttons.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx

from shared.config import get
from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger
from shared.telegram import send_with_keyboard

log = get_logger("bot6.approval.notify")

TG_API = "https://api.telegram.org/bot"
MAX_VIDEO_MB = 48  # Telegram's hard cap is 50 MB for bot uploads


def _token() -> str:
    return get("TELEGRAM_BOT_TOKEN", required=True)  # type: ignore[return-value]


def _chat() -> str:
    return get("TELEGRAM_CHAT_ID", required=True)  # type: ignore[return-value]


def _send_video(path: Path, caption: str = "") -> dict[str, Any] | None:
    if not path.exists():
        return None
    size_mb = path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_VIDEO_MB:
        log.warning("clip %s is %.1fMB — skipping Telegram send", path.name, size_mb)
        return None
    url = f"{TG_API}{_token()}/sendVideo"
    with open(path, "rb") as fh:
        files = {"video": (path.name, fh, "video/mp4")}
        data = {"chat_id": _chat(), "caption": caption[:1024],
                "supports_streaming": "true"}
        try:
            r = httpx.post(url, data=data, files=files, timeout=180.0)
        except Exception as e:  # noqa: BLE001
            log.warning("send_video failed: %s", e)
            return None
    if r.status_code != 200:
        log.warning("send_video %s: %s", r.status_code, r.text[:300])
        return None
    return r.json()


def _format_card(clip_row: dict[str, Any], hooks: dict[str, Any]) -> str:
    score = clip_row.get("llm_virality_score") or 0.0
    brand = clip_row.get("brand") or "?"
    dur = clip_row.get("duration_sec") or 0
    return (
        f"<b>{brand.upper()}</b> · {dur}s · virality {score:.2f}\n"
        f"<i>Pick a hook variant. All 3 are ready for A/B/C posting.</i>\n\n"
        f"<b>A</b> · {_e(hooks.get('hook_a'))}\n"
        f"<b>B</b> · {_e(hooks.get('hook_b'))}\n"
        f"<b>C</b> · {_e(hooks.get('hook_c'))}\n\n"
        f"Caption · {_e(hooks.get('caption'))}"
    )


def _e(s: str | None) -> str:
    if not s:
        return "(missing)"
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))[:300]


def _keyboard(clip_id: str) -> list[list[dict[str, str]]]:
    return [
        [
            {"text": "✅ A", "callback_data": f"b6:approve:{clip_id}:a"},
            {"text": "✅ B", "callback_data": f"b6:approve:{clip_id}:b"},
            {"text": "✅ C", "callback_data": f"b6:approve:{clip_id}:c"},
        ],
        [{"text": "❌ Reject", "callback_data": f"b6:reject:{clip_id}"}],
    ]


def notify_clip(clip_id: str) -> bool:
    row = fetch_one(
        "SELECT c.id, c.brand, c.video_path, c.duration_sec, c.hook_variants, "
        "       cand.llm_virality_score "
        "FROM bot6_clips c "
        "LEFT JOIN bot6_candidates cand ON cand.id = c.candidate_id "
        "WHERE c.id=%s",
        (clip_id,),
    )
    if not row:
        return False
    hooks_raw = row.get("hook_variants")
    if isinstance(hooks_raw, str):
        try:
            hooks = json.loads(hooks_raw)
        except Exception:  # noqa: BLE001
            hooks = {}
    else:
        hooks = hooks_raw or {}

    video = Path(row["video_path"]) if row.get("video_path") else None
    if video:
        _send_video(video, caption=f"[{row['brand']}] clip {clip_id[:8]}")
    try:
        send_with_keyboard(_format_card(row, hooks), keyboard=_keyboard(clip_id))
        return True
    except Exception as e:  # noqa: BLE001
        log.warning("notify_clip %s failed: %s", clip_id, e)
        return False


def notify_batch(limit: int) -> int:
    """Send approval cards for ready+hooked clips not yet notified. We mark
    'rendering' vs 'ready' to distinguish: a clip whose approved_at is still
    NULL is unsent; after a notify we set approved_by='pending_review'."""
    rows = fetch_all(
        "SELECT id FROM bot6_clips "
        "WHERE status='ready' AND hook_variants IS NOT NULL "
        "  AND (approved_by IS NULL OR approved_by='') "
        "ORDER BY rendered_at ASC LIMIT %s",
        (limit,),
    )
    sent = 0
    for r in rows:
        if notify_clip(str(r["id"])):
            execute("UPDATE bot6_clips SET approved_by='pending_review' WHERE id=%s",
                    (r["id"],))
            sent += 1
    return sent
