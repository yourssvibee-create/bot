"""XTTS-v2 long-form voice pipeline.

Clones from a per-niche reference wav (typically a neutral AI sample
generated once and stored in `assets/voices/<niche>.wav`). Long-form
videos (8–15 min) run the whole script through one XTTS inference.

The `TTS` library is heavy (~2GB model download); importing is deferred
to the first call. If the model isn't installed, synthesize() raises
RuntimeError with a hint — the dry-run smoke test skips this module.
"""
from __future__ import annotations

from pathlib import Path

from shared.logging import get_logger

log = get_logger("bot5.tts.xtts")

_MODEL = None


def _load():
    global _MODEL
    if _MODEL is not None:
        return _MODEL
    try:
        from TTS.api import TTS  # type: ignore
    except Exception as e:  # noqa: BLE001
        raise RuntimeError(
            "XTTS-v2 not installed. `pip install TTS` and warm cache "
            "on the render runner before enabling long-form."
        ) from e
    _MODEL = TTS("tts_models/multilingual/multi-dataset/xtts_v2", gpu=False)
    return _MODEL


def synthesize(text: str, reference_wav: Path, out: Path, *, language: str = "en") -> Path:
    model = _load()
    out.parent.mkdir(parents=True, exist_ok=True)
    model.tts_to_file(
        text=text,
        speaker_wav=str(reference_wav),
        language=language,
        file_path=str(out),
    )
    log.info("xtts: %d chars -> %s", len(text), out)
    return out
