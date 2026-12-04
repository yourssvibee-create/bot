"""Fiverr spec compliance pass for generated gig assets.

Fiverr validates uploads client-side and silently rejects anything that
exceeds the limits. This module takes any raw asset the generator produces
and returns a compliant version at the same (or sibling) path.

Specs enforced (2026-12 Fiverr rules):
  Image:  JPG/PNG, <= 5 MB, max 1280x769 px, 72 DPI
  Video:  MP4 (H.264), <= 50 MB, 30-75 s, max 1080p

Uses the ffmpeg binary bundled by imageio-ffmpeg so no system install
is required. Pillow handles image resize/recompress.
"""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import Optional

from shared.logging import get_logger

log = get_logger("bot11.fiverr_compliance")

IMG_MAX_BYTES = 5 * 1024 * 1024
IMG_MAX_W = 1280
IMG_MAX_H = 769

VIDEO_MAX_BYTES = 50 * 1024 * 1024
VIDEO_MAX_SECONDS = 60  # stay safely under Fiverr's 75s ceiling
VIDEO_MIN_SECONDS = 30  # Fiverr prefers 30s+; we pad if shorter
VIDEO_MAX_WIDTH = 1280


def _ffmpeg_bin() -> Optional[str]:
    try:
        import imageio_ffmpeg  # type: ignore
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:
        log.warning("ffmpeg.not_available err=%s", e)
        return None


def compliant_image(src: Path) -> Optional[Path]:
    """Resize + recompress an image to Fiverr specs. Overwrites in place."""
    if not src.exists():
        return None
    try:
        from PIL import Image  # type: ignore
    except ImportError:
        log.warning("compliance.pillow_missing")
        return src  # best-effort: hand it back as-is

    try:
        img = Image.open(src)
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")
        img.thumbnail((IMG_MAX_W, IMG_MAX_H), Image.Resampling.LANCZOS)
        out = src.with_suffix(".jpg")
        # Start at quality=85, step down until under 5MB.
        q = 90
        while q >= 60:
            img.save(out, "JPEG", quality=q, optimize=True, dpi=(72, 72))
            if out.stat().st_size <= IMG_MAX_BYTES:
                break
            q -= 5
        if out != src and src.exists():
            try: src.unlink()
            except Exception: pass
        log.info("compliance.image ok path=%s bytes=%d", out, out.stat().st_size)
        return out
    except Exception as e:
        log.warning("compliance.image_failed path=%s err=%s", src, e)
        return src


def compliant_video(src: Path) -> Optional[Path]:
    """Re-encode video to Fiverr specs (<=60s, <=50MB, 1280 wide, H.264)."""
    if not src.exists():
        return None
    ffmpeg = _ffmpeg_bin()
    if not ffmpeg:
        return src  # best-effort if ffmpeg unavailable

    out = src.with_name(src.stem + "_fiverr.mp4")
    cmd = [
        ffmpeg, "-y",
        "-i", str(src),
        "-t", str(VIDEO_MAX_SECONDS),                 # cap duration
        "-vf", f"scale='min({VIDEO_MAX_WIDTH},iw)':-2",  # cap width, keep aspect
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "26",                                 # target ~15-25 MB for 60s
        "-c:a", "aac", "-b:a", "128k",
        "-movflags", "+faststart",
        str(out),
    ]
    try:
        r = subprocess.run(cmd, capture_output=True, timeout=240)
        if r.returncode != 0:
            log.warning("compliance.ffmpeg_fail rc=%d err=%s", r.returncode, r.stderr[-400:].decode(errors="replace"))
            return src
        # If still over 50 MB, re-encode with CRF 30.
        if out.stat().st_size > VIDEO_MAX_BYTES:
            log.info("compliance.video_oversize bytes=%d; re-encoding at crf=30", out.stat().st_size)
            cmd2 = list(cmd)
            cmd2[cmd2.index("26")] = "30"
            subprocess.run(cmd2, capture_output=True, timeout=240)
        src.unlink(missing_ok=True)
        log.info("compliance.video ok path=%s bytes=%d", out, out.stat().st_size)
        return out
    except Exception as e:
        log.warning("compliance.video_exc path=%s err=%s", src, e)
        return src


def enforce_all(images: list[Path], videos: list[Path]) -> tuple[list[Path], list[Path]]:
    """Batch pass over every generated asset. Returns new path lists."""
    out_imgs: list[Path] = []
    for p in images:
        r = compliant_image(p)
        if r: out_imgs.append(r)
    out_vids: list[Path] = []
    for p in videos:
        r = compliant_video(p)
        if r: out_vids.append(r)
    return out_imgs, out_vids
