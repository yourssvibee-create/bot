"""Generate one 10-second neutral reference WAV per niche for XTTS-v2 cloning.

Writes to `assets/voices/<slug>.wav` using Edge-TTS with the voice named
in bot5_niches.voice_edge. These are the speaker_wav references XTTS-v2
loads at long-form render time.

Idempotent: skips niches whose reference file already exists.
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config as _cfg  # noqa: F401
from shared.db import fetch_all, execute
from shared.logging import get_logger

log = get_logger("bot5.gen_voice_samples")

REFERENCE_TEXT = (
    "This is a neutral reference recording used to clone a consistent "
    "narration style across long-form content. The pace is unhurried. "
    "The delivery is clear. The tone is informative without strain."
)


async def _synth(voice_name: str, out: Path) -> None:
    import edge_tts

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_mp3 = out.with_suffix(".mp3")
    await edge_tts.Communicate(REFERENCE_TEXT, voice_name).save(str(tmp_mp3))

    # Convert mp3 -> wav (mono 22050) via bundled ffmpeg so XTTS is happy.
    import subprocess
    import imageio_ffmpeg

    ff = imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run(
        [ff, "-y", "-i", str(tmp_mp3), "-ac", "1", "-ar", "22050", str(out)],
        check=True, capture_output=True,
    )
    tmp_mp3.unlink(missing_ok=True)


def main() -> int:
    rows = fetch_all("SELECT id, slug, voice_edge FROM bot5_niches WHERE voice_edge IS NOT NULL")
    if not rows:
        print("[voice] no niches yet; run `orchestrator.py bootstrap` first")
        return 1
    out_dir = _BOT_ROOT / "assets" / "voices"
    for n in rows:
        out = out_dir / f"{n['slug']}.wav"
        if out.exists():
            log.info("skip %s (exists)", out)
            continue
        asyncio.run(_synth(n["voice_edge"], out))
        execute(
            "UPDATE bot5_niches SET voice_xtts_sample = %s WHERE id = %s",
            (str(out.relative_to(_BOT_ROOT)), n["id"]),
        )
        log.info("wrote %s", out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
