"""Voice packs — Edge-TTS first; XTTS-v2 reserved for future speaker cloning."""
from __future__ import annotations

import asyncio
from pathlib import Path

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.generate.voice")

_AUDIO_DIR = Path("artifacts/audio/voice")
_AUDIO_DIR.mkdir(parents=True, exist_ok=True)


def generate_voice_pack(lines: list[str], *, voice: str = "en-US-AriaNeural", concept_id: str | None = None) -> int:
    """Create a small set of TTS clips (intros, notification tones). Returns count written."""
    try:
        import edge_tts
    except ImportError:
        log.warning("edge-tts not installed")
        return 0

    written = 0
    for i, text in enumerate(lines):
        slug = f"voice_{(concept_id or 'generic')[:8]}_{i:02d}"
        path = _AUDIO_DIR / f"{slug}.mp3"
        try:
            asyncio.run(_synthesize(text, voice, path))
        except Exception as e:  # noqa: BLE001
            log.warning("edge-tts failed: %s", e)
            continue
        execute(
            """
            INSERT INTO bot16_tracks (concept_id, title, generator, prompt, audio_path,
                                      duration_s, description)
            VALUES (%s, %s, 'edge_tts', %s, %s, NULL, %s)
            """,
            (concept_id, f"voice_{i:02d}", text[:200], str(path), "TTS voice pack clip"),
        )
        written += 1
    return written


async def _synthesize(text: str, voice: str, path: Path) -> None:
    import edge_tts
    await edge_tts.Communicate(text, voice).save(str(path))
