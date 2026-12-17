"""Free-only media generation helpers (image/video/tts).

Everything here rotates across the shared LLM key pool and falls back
across free providers. Zero paid dependencies.
"""
from .image_pool import generate_image, ImageError  # noqa: F401
