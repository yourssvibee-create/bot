"""Signal 3a — transcription via Groq Whisper API.

Chosen over local whisper+torch (~2 GB deps, 10+ min install, slow on CPU)
because:
  - Groq hosts whisper-large-v3 at ~$0.04 / hour of audio — a 90-sec spike
    window costs ~$0.001.
  - No torch/scipy/ctranslate2 locally keeps the bot image under 500 MB.
  - Whisper-large-v3 beats whisper-base quality on noisy stream/podcast
    audio, which is exactly what we feed it.

API: POST https://api.groq.com/openai/v1/audio/transcriptions, multipart
(file=<binary>, model=whisper-large-v3, response_format=verbose_json).
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Optional

import httpx

from shared.config import get
from shared.logging import get_logger

from src.pipeline.downloader import _ffmpeg_bin

log = get_logger("bot6.signals.transcript")

GROQ_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
MODEL = "whisper-large-v3-turbo"  # cheaper + faster, same text quality for clipping
# File-size ceiling Groq enforces for multipart audio uploads.
MAX_UPLOAD_MB = 25


def slice_wav(src_wav: Path, start_sec: int, end_sec: int, out_path: Path) -> bool:
    """ffmpeg trim; returns True on success. Overwrites out_path."""
    ff = _ffmpeg_bin()
    if not ff:
        return False
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        ff, "-y", "-loglevel", "error",
        "-ss", str(max(0, start_sec)),
        "-to", str(end_sec),
        "-i", str(src_wav),
        "-ac", "1", "-ar", "16000",
        str(out_path),
    ]
    try:
        subprocess.run(cmd, check=True, timeout=120)
        return out_path.exists() and out_path.stat().st_size > 0
    except Exception as e:  # noqa: BLE001
        log.warning("slice_wav failed %s..%s: %s", start_sec, end_sec, e)
        return False


def transcribe(wav_path: Path) -> Optional[str]:
    """Return plain-text transcription of a WAV window, or None on error."""
    wav_path = Path(wav_path)
    if not wav_path.exists():
        return None
    size_mb = wav_path.stat().st_size / (1024 * 1024)
    if size_mb > MAX_UPLOAD_MB:
        log.warning("wav %.1fMB exceeds Groq cap %sMB", size_mb, MAX_UPLOAD_MB)
        return None

    key = get("GROQ_API_KEY", required=True)
    headers = {"Authorization": f"Bearer {key}"}
    files = {"file": (wav_path.name, wav_path.read_bytes(), "audio/wav")}
    data = {"model": MODEL, "response_format": "json", "temperature": "0"}

    try:
        with httpx.Client(timeout=90.0) as c:
            r = c.post(GROQ_URL, headers=headers, files=files, data=data)
        if r.status_code != 200:
            log.warning("groq transcribe %s: %s", r.status_code, r.text[:200])
            return None
        payload = r.json()
        return (payload.get("text") or "").strip() or None
    except Exception as e:  # noqa: BLE001
        log.warning("transcribe error: %s", e)
        return None
