"""ffmpeg render pipelines.

Shorts: slides + concatenated per-beat voice mp3s + SRT burn-in -> 9:16 mp4.
Long-form: single XTTS wav + rotating background clips -> 16:9 mp4.

We use imageio-ffmpeg's bundled binary so no system install is needed.
"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

from shared.logging import get_logger

log = get_logger("bot5.render")


def _ffmpeg_bin() -> str:
    import imageio_ffmpeg

    return imageio_ffmpeg.get_ffmpeg_exe()


def _run(args: list[str]) -> None:
    log.debug("ffmpeg %s", " ".join(args))
    r = subprocess.run(args, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"ffmpeg failed ({r.returncode}): {r.stderr[-500:]}")


def probe_duration(path: Path) -> float:
    """Return media duration in seconds. Uses ffprobe from the same bundle folder."""
    ff = _ffmpeg_bin()
    ffprobe = str(Path(ff).parent / "ffprobe")
    if not Path(ffprobe).exists() and not Path(ffprobe + ".exe").exists():
        # imageio-ffmpeg doesn't bundle ffprobe; fall back to ffmpeg -i parse.
        r = subprocess.run([ff, "-i", str(path)], capture_output=True, text=True)
        txt = r.stderr
        for line in txt.splitlines():
            if "Duration:" in line:
                tc = line.split("Duration:")[1].split(",")[0].strip()
                h, m, s = tc.split(":")
                return int(h) * 3600 + int(m) * 60 + float(s)
        raise RuntimeError("could not probe duration")
    r = subprocess.run(
        [ffprobe, "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
        capture_output=True,
        text=True,
    )
    return float(json.loads(r.stdout)["format"]["duration"])


def render_short(
    slides: list[Path],
    voice_clips: list[Path],
    srt: Path,
    out: Path,
    *,
    size: tuple[int, int] = (1080, 1920),
) -> Path:
    """Build a 9:16 short. len(slides) must == len(voice_clips).

    Strategy: for each (slide, clip) pair, generate a sub-mp4 whose video
    is the slide held for the clip's duration, then concat.
    """
    if len(slides) != len(voice_clips):
        raise ValueError("slides and voice_clips must be same length")
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = _ffmpeg_bin()
    tmp_dir = out.parent / f"_tmp_{out.stem}"
    tmp_dir.mkdir(exist_ok=True)
    parts: list[Path] = []

    for i, (slide, clip) in enumerate(zip(slides, voice_clips)):
        part = tmp_dir / f"part_{i:02d}.mp4"
        _run([
            ff, "-y",
            "-loop", "1", "-i", str(slide),
            "-i", str(clip),
            "-c:v", "libx264", "-tune", "stillimage",
            "-c:a", "aac", "-b:a", "128k",
            "-pix_fmt", "yuv420p",
            "-vf", f"scale={size[0]}:{size[1]}:force_original_aspect_ratio=cover",
            "-shortest",
            str(part),
        ])
        parts.append(part)

    concat_list = tmp_dir / "concat.txt"
    concat_list.write_text("\n".join(f"file '{p.as_posix()}'" for p in parts), encoding="utf-8")
    pre_subs = tmp_dir / "joined.mp4"
    _run([ff, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(pre_subs)])

    # Burn captions. ffmpeg's subtitles filter needs an escaped path on Windows.
    srt_esc = str(srt).replace("\\", "/").replace(":", r"\:")
    _run([
        ff, "-y", "-i", str(pre_subs),
        "-vf", f"subtitles='{srt_esc}':force_style='Fontsize=18,Outline=2'",
        "-c:a", "copy",
        str(out),
    ])
    log.info("render_short: %s (%d parts)", out, len(parts))
    return out


def render_longform(
    voice_wav: Path,
    background_clips: list[Path],
    out: Path,
    *,
    size: tuple[int, int] = (1920, 1080),
) -> Path:
    """Build a 16:9 long-form by looping over background clips with a single voice track."""
    if not background_clips:
        raise ValueError("at least one background clip required")
    out.parent.mkdir(parents=True, exist_ok=True)
    ff = _ffmpeg_bin()
    tmp_dir = out.parent / f"_tmp_{out.stem}"
    tmp_dir.mkdir(exist_ok=True)

    concat_list = tmp_dir / "bgs.txt"
    # loop list up to ~15 min equivalent; ffmpeg will trim to audio length via -shortest.
    body = "\n".join(f"file '{p.as_posix()}'" for p in background_clips * 50)
    concat_list.write_text(body, encoding="utf-8")
    bg = tmp_dir / "bg.mp4"
    _run([ff, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(bg)])

    _run([
        ff, "-y",
        "-i", str(bg), "-i", str(voice_wav),
        "-c:v", "libx264", "-c:a", "aac", "-b:a", "192k",
        "-vf", f"scale={size[0]}:{size[1]}:force_original_aspect_ratio=cover",
        "-shortest", "-pix_fmt", "yuv420p",
        "-map", "0:v:0", "-map", "1:a:0",
        str(out),
    ])
    log.info("render_longform: %s", out)
    return out
