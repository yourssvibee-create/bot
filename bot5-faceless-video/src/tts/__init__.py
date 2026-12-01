"""Text-to-speech pipelines.

- edge_tts: fast, free, neutral voices — used for all shorts.
- xtts: XTTS-v2 local model with per-niche reference sample — long-form.
"""
from . import edge_tts_pipeline, xtts_pipeline  # noqa: F401
