"""Asset generator: lifestyle shots + product video.

Images: Flux via HuggingFace (reuses HUGGINGFACE_API_KEY).
Video: Wan 3.0 via HuggingFace (15-sec clip).
Both lazy — if a key is missing, a placeholder PNG is emitted so the
pipeline doesn't stall.
"""
from .generator import generate_images, generate_video

__all__ = ["generate_images", "generate_video"]
