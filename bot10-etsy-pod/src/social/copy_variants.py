"""Groq-generated channel-specific copy for a single listing."""
from __future__ import annotations

from src import llm

CHANNELS = ("pinterest", "instagram", "tiktok", "twitter", "facebook")


def build_all(*, niche: str, concept: str, listing_url: str) -> dict[str, str]:
    return {ch: llm.social_copy(ch, niche, concept, listing_url) for ch in CHANNELS}
