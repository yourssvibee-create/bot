"""Walk approved clips → fan out across the 12-account grid.

For each bot6_clips row where status='ready' AND approved_at IS NOT NULL
AND status NOT marked 'posted', look up every active account that shares
the clip's brand, pick the operator-chosen hook variant (A/B/C encoded
in bot6_clips.approved_by="telegram:a|b|c"), build the caption, and call
the publish bridge.

Two kill-switches must both pass OR the dispatcher runs in dry-run:
    BOT6_POSTING_LIVE must be true   (default false, must be explicit)
    BOT6_DRY_RUN     must be false   (default true, must be explicit)

Even in dry-run we still record bot6_posts rows so the whole pipeline
can be observed end-to-end during the warm-up phase.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg
from src.publish.bridge import PublishRequest, post_sync

log = get_logger("bot6.publish.dispatcher")


def _hooks_for(clip: dict[str, Any]) -> dict[str, str]:
    hv = clip.get("hook_variants")
    if isinstance(hv, str):
        try:
            hv = json.loads(hv)
        except Exception:  # noqa: BLE001
            hv = {}
    return hv or {}


def _variant_from_approved(approved_by: str | None) -> str:
    if not approved_by or ":" not in approved_by:
        return "a"
    v = approved_by.split(":")[-1].lower()
    return v if v in ("a", "b", "c") else "a"


def build_caption(hooks: dict[str, str], variant: str) -> str:
    hook = hooks.get(f"hook_{variant}") or hooks.get("hook_a") or ""
    body = hooks.get("caption") or ""
    # Platform-generic caption — the bot2 adapters trim/wrap per-platform
    # before publishing.
    out = f"{hook}\n\n{body}".strip()
    return out[:2000]


def publish_clip(clip_id: str) -> int:
    """Dispatch one clip across all its brand's active accounts.
    Returns number of post attempts (ok or fail)."""
    clip = fetch_one(
        "SELECT id, brand, video_path, hook_variants, approved_by "
        "FROM bot6_clips WHERE id=%s",
        (clip_id,),
    )
    if not clip or not clip.get("video_path"):
        return 0

    accounts = fetch_all(
        "SELECT id, platform, handle FROM bot6_accounts "
        "WHERE brand=%s AND banned_at IS NULL "
        "  AND warmup_complete_at IS NOT NULL "
        "ORDER BY platform",
        (clip["brand"],),
    )
    if not accounts:
        log.info("no active accounts for brand %s", clip["brand"])
        return 0

    variant = _variant_from_approved(clip.get("approved_by"))
    caption = build_caption(_hooks_for(clip), variant)
    video_path = Path(clip["video_path"])

    # shared.virality pre-publish LLM gate: score the finished clip; reject <70.
    from src.virality_gate import pre_publish_gate
    hooks = _hooks_for(clip)
    gate = pre_publish_gate(
        brand=clip["brand"],
        platform=(accounts[0]["platform"] if accounts else "tiktok"),
        runtime_sec=int(clip.get("duration_sec") or 30),
        hook_text=hooks.get(f"hook_{variant}") or hooks.get("hook_a") or "",
        body_summary=(clip.get("transcript_snippet") or "")[:400],
        audio_is_copyrighted=bool(clip.get("audio_is_copyrighted") or False),
    )
    if not gate["passed"]:
        log.info("virality_gate_rejected clip=%s score=%s rationale=%s",
                 clip_id, gate.get("score"), (gate.get("rationale") or "")[:200])
        execute(
            "UPDATE bot6_clips SET status=%s WHERE id=%s",
            ("rejected_virality", clip_id),
        )
        return 0

    live = _cfg.posting_live_enabled() and not _cfg.dry_run_enabled()
    log.info("publish clip=%s accounts=%d variant=%s live=%s",
             clip_id, len(accounts), variant, live)

    attempts = 0
    any_ok = False
    for acc in accounts:
        req = PublishRequest(
            platform=acc["platform"],
            video_path=video_path,
            caption=caption,
            dry_run=not live,
        )
        res = post_sync(req)
        attempts += 1
        execute(
            "INSERT INTO bot6_posts "
            "(clip_id, account_id, platform, variant, posted_at, post_url, "
            " caption, status, error_log) "
            "VALUES (%s, %s, %s, %s, "
            "        CASE WHEN %s THEN NOW() ELSE NULL END, "
            "        %s, %s, %s, %s)",
            (clip_id, acc["id"], acc["platform"], variant,
             res.ok, res.external_url, caption,
             "posted" if res.ok else "failed",
             (res.error or "")[:400]),
        )
        if res.ok:
            any_ok = True

    execute(
        "UPDATE bot6_clips SET status=%s WHERE id=%s",
        ("posted" if any_ok else "failed", clip_id),
    )
    return attempts


def publish_batch(limit: int) -> int:
    rows = fetch_all(
        "SELECT id FROM bot6_clips "
        "WHERE status='ready' AND approved_at IS NOT NULL "
        "  AND approved_by LIKE 'telegram:%%' "
        "ORDER BY approved_at ASC LIMIT %s",
        (limit,),
    )
    total = 0
    for r in rows:
        total += publish_clip(str(r["id"]))
    return total
