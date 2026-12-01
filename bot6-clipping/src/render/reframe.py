"""Vertical reframe — 16:9 source window -> 1080x1920 center-crop + captions.

Strategy: crop to a 9:16 slice centered on the horizontal midpoint of
the frame (works for talking-head podcast cams, Twitch face-cams, and
most cinematic cuts). Future work could run face/mouth tracking to
pan — Session 6 polish. For now center-crop is the industry default.

Caption burn-in uses ffmpeg's subtitles filter. On Windows ffmpeg
imageio's build sometimes ships without libass; we fall back to a
captionless render (preserving the raw clip + separate SRT file) so a
one-off libass failure never blocks the pipeline.

ffmpeg output: output/clips/<clip_id>.mp4  (1080x1920, H.264 crf 23,
AAC 128k, faststart for social uploads).
"""
from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from shared.logging import get_logger

from src.pipeline.downloader import OUTPUT_ROOT, _ffmpeg_bin
from src.render.captions import Cue, build_cues, write_srt

log = get_logger("bot6.render.reframe")

CLIPS_ROOT = OUTPUT_ROOT.parent / "clips"
TARGET_W = 1080
TARGET_H = 1920

_SUB_STYLE = (
    "FontName=Arial Black,FontSize=22,"
    "PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BackColour=&H90000000,"
    "Bold=1,BorderStyle=1,Outline=4,Shadow=0,"
    "Alignment=2,MarginV=260"
)


@dataclass
class RenderResult:
    ok: bool
    video_path: Optional[Path] = None
    srt_path: Optional[Path] = None
    duration_sec: int = 0
    had_captions: bool = False
    error: Optional[str] = None


def _vf_chain(srt: Optional[Path]) -> str:
    # 1) Center-crop 9:16 from source height, 2) scale to exactly 1080x1920,
    # 3) if captions, draw them. Escape backslashes so ffmpeg takes Windows
    #    paths correctly (D:/bot/... is fine; D:\bot\... needs double-escape).
    base = f"crop=ih*9/16:ih,scale={TARGET_W}:{TARGET_H}:force_original_aspect_ratio=decrease,pad={TARGET_W}:{TARGET_H}:(ow-iw)/2:(oh-ih)/2"
    if not srt:
        return base
    srt_safe = str(srt).replace("\\", "/").replace(":", r"\:")
    return f"{base},subtitles='{srt_safe}':force_style='{_SUB_STYLE}'"


def render(
    clip_id: str,
    source_video: Path,
    start_sec: int,
    end_sec: int,
    transcript: str,
) -> RenderResult:
    """Reframe source_video[start:end] → vertical MP4 with burned captions.
    Idempotent: returns existing path if the output already exists.
    """
    CLIPS_ROOT.mkdir(parents=True, exist_ok=True)
    out = CLIPS_ROOT / f"{clip_id}.mp4"
    srt = CLIPS_ROOT / f"{clip_id}.srt"

    if not source_video.exists():
        return RenderResult(ok=False, error=f"source_missing:{source_video}")
    ff = _ffmpeg_bin()
    if not ff:
        return RenderResult(ok=False, error="ffmpeg_not_available")

    duration = max(0, end_sec - start_sec)
    if duration < 5:
        return RenderResult(ok=False, error=f"window_too_short:{duration}s")

    cues: list[Cue] = build_cues(transcript, duration)
    srt_file: Optional[Path] = write_srt(cues, srt) if cues else None

    if out.exists() and out.stat().st_size > 0:
        return RenderResult(ok=True, video_path=out, srt_path=srt_file,
                            duration_sec=duration, had_captions=bool(cues))

    def _run(with_subs: bool) -> subprocess.CompletedProcess:
        vf = _vf_chain(srt_file if with_subs else None)
        cmd = [
            ff, "-y", "-loglevel", "error",
            "-ss", str(start_sec), "-to", str(end_sec),
            "-i", str(source_video),
            "-vf", vf,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
            "-c:a", "aac", "-b:a", "128k",
            "-movflags", "+faststart",
            "-pix_fmt", "yuv420p",
            str(out),
        ]
        return subprocess.run(cmd, capture_output=True, text=True, timeout=600)

    had_captions = False
    if srt_file:
        res = _run(with_subs=True)
        if res.returncode == 0 and out.exists():
            had_captions = True
        else:
            log.warning("caption burn failed (libass?), falling back: %s",
                        (res.stderr or "")[:200])

    if not out.exists():
        res = _run(with_subs=False)
        if res.returncode != 0 or not out.exists():
            return RenderResult(ok=False, srt_path=srt_file,
                                error=(res.stderr or "ffmpeg_failed")[:400])

    return RenderResult(ok=True, video_path=out, srt_path=srt_file,
                        duration_sec=duration, had_captions=had_captions)
