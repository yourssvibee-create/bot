"""Caption generator — transcript text → SRT with linear timing.

Groq's whisper endpoint returns only a flat text string in `json` mode;
word-level timestamps would need `verbose_json` + an extra call per clip,
and would still disagree with any trim boundary we introduce. For the
first render pass we linearly distribute the transcript across the clip
duration, chunked to ~3 words per cue. That's accurate enough for the
TikTok-style word-pop look; higher-fidelity timing (via force-alignment
on the clipped WAV) is a Session 6 polish job.

Cues target ~0.9 sec each; last cue absorbs any rounding slack.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import List

WORDS_PER_CUE = 3
MIN_CUE_SEC = 0.6
MAX_CUE_SEC = 2.2


@dataclass
class Cue:
    idx: int
    start_sec: float
    end_sec: float
    text: str


def _ts(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    ms = int(round((sec - int(sec)) * 1000))
    if ms == 1000:
        ms = 0
        s += 1
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_cues(transcript: str, duration_sec: float) -> List[Cue]:
    words = [w for w in (transcript or "").split() if w]
    if not words or duration_sec <= 0:
        return []
    chunks: list[list[str]] = []
    for i in range(0, len(words), WORDS_PER_CUE):
        chunks.append(words[i:i + WORDS_PER_CUE])

    per = duration_sec / len(chunks)
    per = max(MIN_CUE_SEC, min(MAX_CUE_SEC, per))
    cues: list[Cue] = []
    for i, chunk in enumerate(chunks):
        start = i * per
        end = start + per
        if i == len(chunks) - 1:
            end = duration_sec
        cues.append(Cue(idx=i + 1, start_sec=start, end_sec=min(end, duration_sec),
                        text=" ".join(chunk).upper()))
    return cues


def write_srt(cues: List[Cue], out_path: Path) -> Path:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    lines: list[str] = []
    for c in cues:
        lines.append(str(c.idx))
        lines.append(f"{_ts(c.start_sec)} --> {_ts(c.end_sec)}")
        lines.append(c.text)
        lines.append("")
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
