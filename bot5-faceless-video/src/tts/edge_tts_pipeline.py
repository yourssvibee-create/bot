"""Edge-TTS short-form voice pipeline.

Renders a script's beats to a single wav/mp3 by concatenating per-beat
Edge-TTS calls. Used for shorts (<=75s). Free, no auth.
"""
from __future__ import annotations

import asyncio
from pathlib import Path

from shared.logging import get_logger

log = get_logger("bot5.tts.edge")


async def _synth_one(text: str, voice: str, out: Path) -> None:
    import edge_tts

    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(out))


def synthesize_beats(beats: list[dict], voice: str, out_dir: Path) -> list[Path]:
    """Render each beat.text to its own mp3. Returns ordered file paths."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths: list[Path] = []

    async def run() -> None:
        for i, b in enumerate(beats):
            p = out_dir / f"beat_{i:02d}_{b['beat']}.mp3"
            await _synth_one(b["text"], voice, p)
            paths.append(p)

    asyncio.run(run())
    log.info("edge-tts: %d beats rendered to %s", len(paths), out_dir)
    return paths
