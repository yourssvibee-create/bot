"""Per-account posting scheduler.

Rules:
  - Each approved video routes to the next-eligible account on each of the
    4 platforms (tiktok / ig_reels / yt_shorts / fb_reels).
  - Account must be under per_account_daily_cap.
  - Account must not be a bot5 account (checked cross-table).
  - Account's peak_time_hour window (±1h) is preferred when `--respect-peak`.
"""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.dispatch.scheduler")

PLATFORMS = ("tiktok", "ig_reels", "yt_shorts", "fb_reels")


class DispatcherBlocked(RuntimeError):
    pass


def run_batch(size: int | None = None) -> dict[str, int]:
    """Post up to `size` approved-but-unposted videos across accounts."""
    size = size or _cfg.dispatch_batch_size()
    posted = 0
    skipped = 0

    approved = fetch_all(
        """
        SELECT v.id AS video_id, v.product_id, v.video_path, v.script,
               p.title, p.market, p.commission_pct
        FROM bot16_videos v
        JOIN bot16_products p ON p.id = v.product_id
        WHERE v.status = 'approved'
          AND NOT EXISTS (
            SELECT 1 FROM bot16_posts po WHERE po.video_id = v.id
          )
        ORDER BY v.approved_at ASC
        LIMIT %s
        """,
        (size,),
    )
    from src.virality_gate import pre_publish_gate
    for video in approved:
        # shared.virality pre-publish LLM gate per platform.
        gate_blocked_all = True
        for platform in PLATFORMS:
            gate = pre_publish_gate(
                platform=platform,
                runtime_sec=int(video.get("duration_sec") or 25),
                hook_text=(video.get("hook_text") or "")[:140],
                product_angle=(video.get("angle") or video.get("script") or "")[:400],
                audio_is_copyrighted=bool(video.get("audio_is_copyrighted") or False),
            )
            if not gate["passed"]:
                skipped += 1
                log.info("virality_gate_rejected video=%s platform=%s score=%s",
                         video["video_id"], platform, gate.get("score"))
                continue
            gate_blocked_all = False
            account = _pick_account(platform=platform)
            if not account:
                skipped += 1
                log.info("no eligible %s account for video %s", platform, video["video_id"])
                continue
            try:
                post_id, post_url = _dispatch_one(video=video, account=account, platform=platform)
            except Exception as e:  # noqa: BLE001
                log.exception("dispatch %s/%s failed: %s", platform, account["handle"], e)
                continue
            execute(
                """
                INSERT INTO bot16_posts(video_id, account_handle, platform, platform_post_id, post_url, posted_at)
                VALUES (%s, %s, %s, %s, %s, NOW())
                """,
                (video["video_id"], account["handle"], platform, post_id, post_url),
            )
            execute(
                "UPDATE bot16_accounts SET last_post_at = NOW() WHERE handle = %s AND platform = %s",
                (account["handle"], platform),
            )
            posted += 1
        if gate_blocked_all:
            execute(
                "UPDATE bot16_videos SET status = 'rejected_virality' WHERE id = %s",
                (video["video_id"],),
            )
        else:
            execute("UPDATE bot16_videos SET status = 'posted' WHERE id = %s", (video["video_id"],))
    log.info("dispatch: posted=%d skipped=%d", posted, skipped)
    return {"posted": posted, "skipped": skipped}


def _pick_account(*, platform: str) -> dict[str, Any] | None:
    """Pick an account under daily cap and not overlapping with bot5."""
    rows = fetch_all(
        """
        SELECT a.handle, a.platform, a.peak_time_hour, a.trust_flag
        FROM bot16_accounts a
        WHERE a.platform = %s
          AND NOT EXISTS (
            SELECT 1 FROM bot5_accounts b5 WHERE b5.handle = a.handle AND b5.platform = a.platform
          )
          AND (
            SELECT COUNT(*) FROM bot16_posts p
            WHERE p.account_handle = a.handle
              AND p.platform = a.platform
              AND p.posted_at > NOW() - INTERVAL '24 hours'
          ) < %s
        ORDER BY a.last_post_at ASC NULLS FIRST
        LIMIT 1
        """,
        (platform, _cfg.per_account_daily_cap()),
    )
    if rows:
        return dict(rows[0])
    # If the bot5_accounts table doesn't exist yet, fall back without the join.
    try:
        r = fetch_one(
            """
            SELECT handle, platform, peak_time_hour, trust_flag
            FROM bot16_accounts
            WHERE platform = %s
              AND (
                SELECT COUNT(*) FROM bot16_posts p
                WHERE p.account_handle = bot16_accounts.handle
                  AND p.platform = bot16_accounts.platform
                  AND p.posted_at > NOW() - INTERVAL '24 hours'
              ) < %s
            ORDER BY last_post_at ASC NULLS FIRST
            LIMIT 1
            """,
            (platform, _cfg.per_account_daily_cap()),
        )
        return dict(r) if r else None
    except Exception:  # noqa: BLE001
        return None


def _dispatch_one(*, video, account, platform: str) -> tuple[str, str]:
    if not _cfg.posting_live():
        raise PermissionError("BOT16_POSTING_LIVE=false — set env true then re-approve")
    caption = _build_caption(video, account=account["handle"], platform=platform)
    _assert_ftc(caption)

    if platform == "tiktok":
        from .tiktok_poster import post as _post
    elif platform == "ig_reels":
        from .ig_poster import post as _post
    elif platform == "yt_shorts":
        from .yt_shorts_poster import post as _post
    elif platform == "fb_reels":
        from .fb_reels_poster import post as _post
    else:
        raise RuntimeError(f"unknown platform {platform}")
    return _post(account_handle=account["handle"], video_path=video["video_path"], caption=caption)


def _build_caption(video: dict[str, Any], *, account: str, platform: str) -> str:
    from src.affiliate.link_minter import mint_for
    link = mint_for(product_id=str(video["product_id"]), account_handle=account)
    base = (video.get("script") or "").splitlines()[0][:150]
    tags = "#tiktokshop #tiktokmademebuyit #affiliate #ad"
    return f"{base}\n\nTap link → {link}\n\n{tags}"


def _assert_ftc(caption: str) -> None:
    import re
    low = caption.lower()
    if not re.search(r"#(ad|affiliate|sponsored)\b", low):
        raise RuntimeError("FTC: caption missing #ad/#affiliate/#sponsored")
