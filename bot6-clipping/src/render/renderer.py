"""Clip renderer — the Session 4 end-to-end step.

For each candidate that:
    - has signals_met >= 2
    - has llm_virality_score >= VIRALITY_FLOOR
    - belongs to a parent whose source .mp4 is on disk
    - has no bot6_clips row yet

we:
    1. slice + vertical reframe + burn captions → output/clips/<clip_id>.mp4
    2. build 6 thumbnail variants    → output/thumbs/<clip_id>_v{0..2}{a,b}.jpg
    3. insert bot6_clips row with status='ready'

The hook_variants column stays empty here — LLM hook generation is its own
step in Session 5 (Telegram approval UI), so each clip is rendered once
and then annotated with A/B/C variants before posting.
"""
from __future__ import annotations

from pathlib import Path
from typing import List
from uuid import uuid4

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src.pipeline.downloader import OUTPUT_ROOT
from src.render.reframe import render
from src.thumbnails.factory import build as build_thumbs

log = get_logger("bot6.render.renderer")

VIRALITY_FLOOR = 0.50


def render_candidate(candidate_id: str) -> str | None:
    """Return new clip_id on success, None on failure/skip."""
    cand = fetch_one(
        "SELECT id, brand, source_url, window_start_sec, window_end_sec, "
        "       transcript_snippet, signals_met, llm_virality_score "
        "FROM bot6_candidates WHERE id=%s",
        (candidate_id,),
    )
    if not cand:
        return None

    if (cand["signals_met"] or 0) < 2 or (cand["llm_virality_score"] or 0) < VIRALITY_FLOOR:
        log.info("skip cand=%s signals=%s llm=%s",
                 cand["id"], cand["signals_met"], cand["llm_virality_score"])
        return None

    source_video = _locate_source_video(cand["source_url"], cand["id"])
    if not source_video:
        execute(
            "UPDATE bot6_candidates SET status='rejected', rejection_reason=%s WHERE id=%s",
            ("source_video_not_on_disk", cand["id"]),
        )
        return None

    clip_id = str(uuid4())
    res = render(
        clip_id=clip_id,
        source_video=source_video,
        start_sec=int(cand["window_start_sec"] or 0),
        end_sec=int(cand["window_end_sec"] or 0),
        transcript=cand["transcript_snippet"] or "",
    )
    if not res.ok or not res.video_path:
        log.warning("render failed cand=%s: %s", cand["id"], res.error)
        execute(
            "UPDATE bot6_candidates SET status='rejected', rejection_reason=%s WHERE id=%s",
            (f"render_failed: {(res.error or '')[:180]}", cand["id"]),
        )
        return None

    thumbs = build_thumbs(
        clip_id=clip_id,
        video_path=res.video_path,
        duration_sec=res.duration_sec,
        brand=cand["brand"],
    )

    execute(
        "INSERT INTO bot6_clips "
        "(id, candidate_id, brand, video_path, duration_sec, "
        " thumbnail_paths, burn_in_caption_srt, rendered_at, status) "
        "VALUES (%s, %s, %s, %s, %s, %s, %s, NOW(), 'ready')",
        (
            clip_id, cand["id"], cand["brand"],
            str(res.video_path),
            res.duration_sec,
            [str(p) for p in thumbs],
            (res.srt_path and res.srt_path.read_text(encoding="utf-8"))
            if res.srt_path else None,
            # status set inline above.
        ),
    )
    execute(
        "UPDATE bot6_candidates SET status='rendered' WHERE id=%s",
        (cand["id"],),
    )
    log.info("rendered clip=%s thumbs=%d captions=%s",
             clip_id, len(thumbs), res.had_captions)
    return clip_id


def _locate_source_video(source_url: str, child_id: str) -> Path | None:
    """Our child candidates share source_url with a parent that was downloaded
    under the parent's own id (output/sources/<parent_id>.mp4). Walk back by
    source_url match."""
    direct = OUTPUT_ROOT / f"{child_id}.mp4"
    if direct.exists():
        return direct
    row = fetch_one(
        "SELECT id FROM bot6_candidates WHERE source_url=%s AND window_end_sec > 0 "
        "ORDER BY discovered_at ASC LIMIT 1",
        (source_url,),
    )
    if row:
        parent_mp4 = OUTPUT_ROOT / f"{row['id']}.mp4"
        if parent_mp4.exists():
            return parent_mp4
    return None


def render_batch(limit: int) -> List[str]:
    rows = fetch_all(
        "SELECT id FROM bot6_candidates "
        "WHERE status='scored' AND signals_met >= 2 "
        "  AND llm_virality_score >= %s "
        "ORDER BY llm_virality_score DESC LIMIT %s",
        (VIRALITY_FLOOR, limit),
    )
    produced: list[str] = []
    for r in rows:
        cid = render_candidate(str(r["id"]))
        if cid:
            produced.append(cid)
    return produced
