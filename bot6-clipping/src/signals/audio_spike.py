"""Signal 1 — audio-spike detector.

Reads the mono 16kHz WAV that the downloader produced and finds windows
where loudness jumps above the surrounding baseline. No scipy, no numpy —
just the stdlib `wave` module + the `array` module. A 2-hour mono 16kHz
WAV is ~230 MB of int16 samples; we stream it in 1-second bins (32 KB
each) and never hold the whole thing in memory.

Heuristic: RMS per 1-sec bin, compare to the rolling mean of the
previous 30 seconds. Any bin whose RMS is >= 1.5x that baseline AND
>= 1500 (int16 units, roughly -26 dBFS) starts a "spike window". The
window extends while consecutive bins stay above 1.2x baseline, and we
pad +/- 15 seconds for context. Overlapping windows are merged.

Returns a list of (start_sec, end_sec, score) tuples where score in
[0..1] is min(ratio / 3.0, 1.0) — a 3x spike maxes the score out.
"""
from __future__ import annotations

import array
import math
import wave
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

BIN_SEC = 1.0
BASELINE_WINDOW_SEC = 30
RATIO_TRIGGER = 1.5
RATIO_SUSTAIN = 1.2
MIN_ABSOLUTE_RMS = 1500  # int16 units — silence rooms sit ~100-400
WINDOW_PAD_SEC = 15
MIN_WINDOW_SEC = 20
MAX_WINDOW_SEC = 120  # clipable moments cap at 2 min


@dataclass
class Spike:
    start_sec: int
    end_sec: int
    score: float  # 0..1


def _rms(samples: array.array) -> float:
    if not samples:
        return 0.0
    s = 0
    for x in samples:
        s += x * x
    return math.sqrt(s / len(samples))


def find_spikes(wav_path: Path | str) -> List[Spike]:
    """Return merged spike windows. Empty list on very short/silent audio."""
    wav_path = Path(wav_path)
    if not wav_path.exists():
        return []

    with wave.open(str(wav_path), "rb") as wf:
        if wf.getsampwidth() != 2 or wf.getnchannels() != 1:
            # Downloader always produces mono int16 — anything else: refuse.
            return []
        sr = wf.getframerate()
        total = wf.getnframes()
        if total < sr * 10:
            return []

        bin_frames = int(sr * BIN_SEC)
        rms_bins: list[float] = []
        while True:
            raw = wf.readframes(bin_frames)
            if not raw:
                break
            samples = array.array("h")
            samples.frombytes(raw)
            rms_bins.append(_rms(samples))

    if len(rms_bins) < BASELINE_WINDOW_SEC + 5:
        return []

    spikes: list[Spike] = []
    in_window = False
    w_start = 0
    w_peak_ratio = 0.0

    for i, cur in enumerate(rms_bins):
        lo = max(0, i - BASELINE_WINDOW_SEC)
        prior = rms_bins[lo:i]
        if not prior:
            continue
        base = sum(prior) / len(prior)
        if base < 50:  # whole clip essentially silent — ignore
            continue
        ratio = cur / base

        if not in_window:
            if ratio >= RATIO_TRIGGER and cur >= MIN_ABSOLUTE_RMS:
                in_window = True
                w_start = i
                w_peak_ratio = ratio
        else:
            w_peak_ratio = max(w_peak_ratio, ratio)
            if ratio < RATIO_SUSTAIN or (i - w_start) >= MAX_WINDOW_SEC:
                _emit(spikes, w_start, i, w_peak_ratio)
                in_window = False
                w_peak_ratio = 0.0

    if in_window:
        _emit(spikes, w_start, len(rms_bins), w_peak_ratio)

    return _merge_overlapping(spikes)


def _emit(out: list[Spike], start_bin: int, end_bin: int, peak_ratio: float) -> None:
    start = max(0, start_bin - WINDOW_PAD_SEC)
    end = end_bin + WINDOW_PAD_SEC
    if end - start < MIN_WINDOW_SEC:
        end = start + MIN_WINDOW_SEC
    if end - start > MAX_WINDOW_SEC:
        end = start + MAX_WINDOW_SEC
    score = min(peak_ratio / 3.0, 1.0)
    out.append(Spike(start_sec=start, end_sec=end, score=round(score, 3)))


def _merge_overlapping(spikes: list[Spike]) -> list[Spike]:
    if not spikes:
        return []
    spikes.sort(key=lambda s: s.start_sec)
    merged: list[Spike] = [spikes[0]]
    for s in spikes[1:]:
        last = merged[-1]
        if s.start_sec <= last.end_sec:
            merged[-1] = Spike(
                start_sec=last.start_sec,
                end_sec=max(last.end_sec, s.end_sec),
                score=max(last.score, s.score),
            )
        else:
            merged.append(s)
    return merged


def summarize(spikes: List[Spike]) -> Tuple[int, float]:
    """(count, mean_score) — convenience for logs."""
    if not spikes:
        return 0, 0.0
    return len(spikes), round(sum(s.score for s in spikes) / len(spikes), 3)
