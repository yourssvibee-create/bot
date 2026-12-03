"""Thin wrapper that calls Bot 5's render pipeline for a scripted product.

Delegates to Bot 5 modules so Bot 16 never duplicates the render stack.
If Bot 5's helpers aren't importable (older checkout), falls back to a
minimal edge-tts + ffmpeg path that still produces a usable mp4.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path
from typing import Any

from shared.logging import get_logger

log = get_logger("bot16.generate.pipeline")

_OUT_ROOT = Path(__file__).resolve().parents[2] / "output" / "videos"


def render_video(*, product: dict[str, Any], angle: str, script: str) -> dict[str, Any]:
    """Returns {voice_path, video_path, thumbnails: [paths]}."""
    pid = str(product["id"])
    out_dir = _OUT_ROOT / pid / angle
    out_dir.mkdir(parents=True, exist_ok=True)

    voice_path = out_dir / "voice.mp3"
    video_path = out_dir / "final.mp4"
    thumbs: list[str] = []

    _render_voice(script=script, out=voice_path)

    try:
        # Prefer Bot 5's full pipeline for visuals + captions + ffmpeg.
        _bot5_render(product=product, angle=angle, script=script, voice_path=voice_path, out_video=video_path, thumbs=thumbs)
    except Exception as e:  # noqa: BLE001
        log.warning("bot5 pipeline unavailable (%s) — using slideshow fallback", e)
        _fallback_render(product=product, voice_path=voice_path, out_video=video_path, out_dir=out_dir, thumbs=thumbs)

    return {
        "voice_path": str(voice_path),
        "video_path": str(video_path),
        "thumbnails": thumbs,
    }


def _render_voice(*, script: str, out: Path) -> None:
    try:
        import edge_tts  # type: ignore
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"edge-tts missing: {e}") from e
    import asyncio
    async def _do():
        comm = edge_tts.Communicate(script, "en-US-AndrewNeural")
        await comm.save(str(out))
    asyncio.run(_do())


def _bot5_render(*, product, angle, script, voice_path, out_video, thumbs) -> None:
    """Try Bot 5's visual + render helpers."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "bot5-faceless-video"))
    try:
        from src.render.compose import compose_vertical_video  # type: ignore[import-not-found]
        from src.visual.broll import fetch_broll_for  # type: ignore[import-not-found]
        from src.thumbnail.generate import generate_thumbnails  # type: ignore[import-not-found]
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(f"bot5 modules not importable: {e}") from e

    broll_paths = fetch_broll_for(
        query=(product.get("title") or ""), angle=angle, out_dir=out_video.parent
    )
    compose_vertical_video(
        voice_path=str(voice_path),
        broll_paths=broll_paths,
        caption_text=script,
        out_path=str(out_video),
    )
    for p in generate_thumbnails(video_path=str(out_video), product=product, n=3):
        thumbs.append(str(p))


def _fallback_render(*, product, voice_path, out_video, out_dir, thumbs) -> None:
    """Minimal: pin cover image for the voice duration into a 1080x1920 mp4."""
    cover = out_dir / "cover.jpg"
    _download_cover(product.get("cover_image_url"), cover)
    duration = _probe_duration(voice_path)
    cmd = [
        "ffmpeg", "-y",
        "-loop", "1", "-i", str(cover),
        "-i", str(voice_path),
        "-c:v", "libx264", "-tune", "stillimage",
        "-c:a", "aac", "-b:a", "192k", "-pix_fmt", "yuv420p",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=cover,crop=1080:1920",
        "-t", f"{duration:.2f}",
        str(out_video),
    ]
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=300)
    except Exception as e:  # noqa: BLE001
        log.exception("ffmpeg fallback failed: %s", e)
        raise
    thumbs.append(str(cover))


def _download_cover(url: str | None, out: Path) -> None:
    if not url:
        out.write_bytes(b"")
        return
    import httpx
    try:
        r = httpx.get(url, timeout=30)
        r.raise_for_status()
        out.write_bytes(r.content)
    except Exception as e:  # noqa: BLE001
        log.warning("cover dl failed: %s", e)
        out.write_bytes(b"")


def _probe_duration(voice_path: Path) -> float:
    try:
        r = subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration",
             "-of", "default=noprint_wrappers=1:nokey=1", str(voice_path)],
            capture_output=True, text=True, check=True, timeout=30,
        )
        return float(r.stdout.strip() or 30.0)
    except Exception:  # noqa: BLE001
        return 30.0
