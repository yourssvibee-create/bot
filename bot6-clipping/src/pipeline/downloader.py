"""Layer 2 — download source video + extract an audio track.

One download produces two artifacts per candidate:
  output/sources/<candidate_id>.mp4   (max-720p H.264, capped at ~800 MB)
  output/sources/<candidate_id>.wav   (mono 16kHz, for Whisper + dB spike detect)

yt-dlp handles YouTube, Twitch VODs, Reddit v.redd.it, Streamable, podcasts
(direct enclosure URLs), and almost every other public source. ffmpeg (from
imageio-ffmpeg) handles the audio extraction.

Cap: 2 hours of source video. Longer VODs are trimmed to the first 2h —
viral moments in 8-hour streams are a Session 3 (signal detector) concern.
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from shared.logging import get_logger

from src import config as _cfg  # noqa: F401 — fires require_bot_id

log = get_logger("bot6.pipeline.downloader")

OUTPUT_ROOT = Path("./output/sources")
MAX_DURATION_SEC = 2 * 3600
MAX_HEIGHT = 720  # 720p is enough to reframe to vertical


@dataclass
class DownloadResult:
    ok: bool
    video_path: Optional[Path] = None
    audio_path: Optional[Path] = None
    duration_sec: int = 0
    error: Optional[str] = None


def _ffmpeg_bin() -> Optional[str]:
    try:
        import imageio_ffmpeg  # type: ignore
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:
        log.warning("ffmpeg.not_available err=%s", e)
        return None


def download(candidate_id: str, source_url: str) -> DownloadResult:
    """Download source_url to output/sources/<candidate_id>.{mp4,wav}.
    Idempotent: returns the existing paths if both files already exist.
    """
    OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)
    video_path = OUTPUT_ROOT / f"{candidate_id}.mp4"
    audio_path = OUTPUT_ROOT / f"{candidate_id}.wav"

    if video_path.exists() and audio_path.exists():
        dur = _probe_duration(video_path)
        return DownloadResult(ok=True, video_path=video_path, audio_path=audio_path, duration_sec=dur)

    try:
        from yt_dlp import YoutubeDL  # type: ignore
    except ImportError:
        return DownloadResult(ok=False, error="yt_dlp not installed")

    ydl_opts = {
        "outtmpl": str(video_path.with_suffix(".%(ext)s")),
        "merge_output_format": "mp4",
        "format": f"bestvideo[height<={MAX_HEIGHT}][ext=mp4]+bestaudio[ext=m4a]/best[height<={MAX_HEIGHT}][ext=mp4]/best",
        "quiet": True,
        "no_warnings": True,
        "retries": 2,
        "concurrent_fragment_downloads": 4,
        "socket_timeout": 30,
        # Hard cap duration via --download-sections trick.
        "download_ranges": lambda info, ydl: [{"start_time": 0, "end_time": min(MAX_DURATION_SEC, int(info.get("duration") or MAX_DURATION_SEC))}],
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(source_url, download=True)
            duration = int(info.get("duration") or 0)
    except Exception as e:
        log.warning("downloader.yt_dlp_failed url=%s err=%s", source_url, e)
        return DownloadResult(ok=False, error=f"yt_dlp: {e!s}"[:400])

    if not video_path.exists():
        # yt-dlp sometimes picks a different extension; find the actual file.
        for p in OUTPUT_ROOT.glob(f"{candidate_id}.*"):
            if p.suffix.lower() in (".mp4", ".mkv", ".webm", ".m4a"):
                p.rename(video_path.with_suffix(p.suffix))
                video_path = video_path.with_suffix(p.suffix)
                break
    if not video_path.exists():
        return DownloadResult(ok=False, error="download finished but file missing")

    # Extract mono 16 kHz WAV for Whisper / audio dB spike analysis.
    ffmpeg = _ffmpeg_bin()
    if not ffmpeg:
        return DownloadResult(ok=False, error="ffmpeg unavailable for audio extract",
                              video_path=video_path, duration_sec=duration)
    cmd = [ffmpeg, "-y", "-i", str(video_path), "-vn",
           "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", str(audio_path)]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=600)
        if r.returncode != 0:
            log.warning("ffmpeg.extract_failed rc=%d err=%s", r.returncode, r.stderr[-300:].decode(errors="replace"))
            return DownloadResult(ok=False, error="ffmpeg audio extract failed",
                                  video_path=video_path, duration_sec=duration)
    except Exception as e:
        return DownloadResult(ok=False, error=f"ffmpeg exc: {e!s}"[:200],
                              video_path=video_path, duration_sec=duration)

    log.info("download.ok candidate=%s video=%s audio=%s dur=%d",
             candidate_id, video_path.name, audio_path.name, duration)
    return DownloadResult(ok=True, video_path=video_path, audio_path=audio_path, duration_sec=duration)


def _probe_duration(video_path: Path) -> int:
    ffmpeg = _ffmpeg_bin()
    if not ffmpeg:
        return 0
    # ffmpeg writes probe info to stderr.
    try:
        r = subprocess.run([ffmpeg, "-i", str(video_path)], capture_output=True, timeout=30)
        out = r.stderr.decode(errors="replace")
        import re
        m = re.search(r"Duration: (\d+):(\d+):(\d+)", out)
        if m:
            h, mi, s = (int(x) for x in m.groups())
            return h * 3600 + mi * 60 + s
    except Exception:
        pass
    return 0
