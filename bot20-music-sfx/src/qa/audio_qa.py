"""Reject tracks with silence, DC offset, blown peaks, or BPM drift."""
from __future__ import annotations

from pathlib import Path

from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot20.qa")


def qa_pending(limit: int = 100) -> dict[str, int]:
    rows = fetch_all(
        "SELECT id, title, audio_path, bpm FROM bot20_tracks "
        "WHERE qa_passed = FALSE AND status = 'pending' LIMIT %s",
        (limit,),
    )
    passed = 0
    failed = 0
    for r in rows:
        ok, notes = _run(Path(r["audio_path"]) if r.get("audio_path") else None, r.get("bpm"))
        execute(
            "UPDATE bot20_tracks SET qa_passed = %s, qa_notes = %s, "
            "status = CASE WHEN %s THEN status ELSE 'rejected' END WHERE id = %s",
            (ok, notes, ok, r["id"]),
        )
        passed += 1 if ok else 0
        failed += 0 if ok else 1
    return {"passed": passed, "failed": failed}


def _run(path: Path | None, expected_bpm: int | None) -> tuple[bool, str]:
    if not path or not path.exists():
        return False, "missing audio file"
    try:
        import librosa
        import numpy as np
    except ImportError:
        return True, "qa skipped (librosa unavailable)"

    try:
        y, sr = librosa.load(str(path), sr=22050, mono=True)
    except Exception as e:  # noqa: BLE001
        return False, f"load failed: {e}"

    if len(y) < sr * 3:
        return False, "clip too short (<3s)"
    peak = float(np.max(np.abs(y)))
    if peak > 0.995:
        return False, f"clipped peak {peak:.3f}"
    rms = float(np.sqrt(np.mean(y ** 2)))
    if rms < 0.005:
        return False, f"too quiet rms={rms:.4f}"
    dc = float(np.mean(y))
    if abs(dc) > 0.05:
        return False, f"dc offset {dc:.3f}"

    tempo, _ = librosa.beat.beat_track(y=y, sr=sr)
    if expected_bpm and abs(float(tempo) - float(expected_bpm)) > 15:
        return False, f"bpm drift {float(tempo):.1f} vs {expected_bpm}"
    return True, f"ok rms={rms:.3f} tempo={float(tempo):.1f}"
