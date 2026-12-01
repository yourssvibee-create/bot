"""Layer 3 orchestrator — merges audio_spike + transcript + keywords.

For a candidate whose source has been downloaded:
  1. find_spikes(candidate_wav)     → list of (start, end, score)
  2. for each spike:
     - slice → transcribe → score keywords
     - record a child candidate row (window_start/end, scores,
       transcript_snippet) with status='scored'
  3. the ORIGINAL "parent" candidate row (the whole VOD) is marked
     'dead' so it doesn't re-trigger.

Each spike window needs >=2 of 4 signals to survive. Only audio +
keyword are computed here; chat_spike and engagement_velocity are
noop-zero placeholders for now (chat needs Twitch IRC VOD scraping,
engagement needs the source platform's API poll loop — Session 5/6).
"""
from __future__ import annotations

from pathlib import Path
from typing import Iterable

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src.pipeline.downloader import OUTPUT_ROOT
from src.signals import audio_spike, keywords, transcript

log = get_logger("bot6.signals.detector")

SCRATCH = OUTPUT_ROOT.parent / "scratch_windows"
SIGNALS_REQUIRED = 2
AUDIO_SPIKE_PASS = 0.40
KEYWORD_PASS = 0.33


def detect_for_candidate(candidate_id: str) -> int:
    """Return number of spike-window child candidates emitted."""
    parent = fetch_one(
        "SELECT id, brand, source_url FROM bot6_candidates WHERE id=%s",
        (candidate_id,),
    )
    if not parent:
        log.warning("no such candidate %s", candidate_id)
        return 0

    wav = OUTPUT_ROOT / f"{candidate_id}.wav"
    if not wav.exists():
        log.warning("no downloaded wav for %s", candidate_id)
        execute(
            "UPDATE bot6_candidates SET status='rejected', rejection_reason=%s WHERE id=%s",
            ("no_wav_on_disk", candidate_id),
        )
        return 0

    spikes = audio_spike.find_spikes(wav)
    cnt, mean = audio_spike.summarize(spikes)
    log.info("candidate=%s spikes=%d mean_score=%.2f", candidate_id, cnt, mean)
    if not spikes:
        execute(
            "UPDATE bot6_candidates SET status='dead', rejection_reason='no_audio_spikes' "
            "WHERE id=%s", (candidate_id,),
        )
        return 0

    brand = parent["brand"]
    source_url = parent["source_url"]
    emitted = 0

    for i, sp in enumerate(spikes):
        win_path = SCRATCH / f"{candidate_id}_{i:03d}.wav"
        if not transcript.slice_wav(wav, sp.start_sec, sp.end_sec, win_path):
            continue

        text = transcript.transcribe(win_path) or ""
        kw_score, kw_cats = keywords.score(text, brand)

        signals_met = 0
        if sp.score >= AUDIO_SPIKE_PASS:
            signals_met += 1
        if kw_score >= KEYWORD_PASS:
            signals_met += 1
        # chat_spike + engagement_velocity: not scored here (Session 5/6).

        if signals_met < SIGNALS_REQUIRED:
            # Audit, then keep going.
            execute(
                "INSERT INTO bot6_rejected (candidate_id, rejected_by, reason, signals_snapshot) "
                "VALUES (%s, 'signal_gate', %s, %s::jsonb)",
                (candidate_id, f"signals_met={signals_met}",
                 _snapshot(sp.score, kw_score, kw_cats, text)),
            )
            try:
                win_path.unlink()
            except Exception:  # noqa: BLE001
                pass
            continue

        execute(
            "INSERT INTO bot6_candidates "
            "(source_id, brand, source_url, window_start_sec, window_end_sec, "
            " audio_spike_score, keyword_hit_score, signals_met, "
            " transcript_snippet, status) "
            "SELECT source_id, %s, %s, %s, %s, %s, %s, %s, %s, 'scored' "
            "FROM bot6_candidates WHERE id=%s",
            (brand, source_url, sp.start_sec, sp.end_sec,
             sp.score, kw_score, signals_met, text[:2000], candidate_id),
        )
        emitted += 1

    execute(
        "UPDATE bot6_candidates SET status='dead', rejection_reason=%s WHERE id=%s",
        (f"parent_of_{emitted}_windows", candidate_id),
    )
    return emitted


def _snapshot(audio: float, kw: float, cats: Iterable[str], text: str) -> str:
    import json
    return json.dumps({
        "audio_spike": audio,
        "keyword_hit": kw,
        "kw_categories": list(cats),
        "transcript_head": text[:280],
    })


def detect_batch(limit: int) -> int:
    """Walk N parent candidates that have a .wav on disk and process them."""
    rows = fetch_all(
        "SELECT c.id FROM bot6_candidates c "
        "WHERE c.status='scored' AND c.audio_spike_score = 0 "
        "ORDER BY c.discovered_at DESC LIMIT %s",
        (limit,),
    )
    total = 0
    for r in rows:
        cid = str(r["id"])
        if not (OUTPUT_ROOT / f"{cid}.wav").exists():
            continue
        total += detect_for_candidate(cid)
    return total
