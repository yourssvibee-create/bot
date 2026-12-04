"""Per-brand voice layer for Bot 6.

Three identities, each with its own hook generator, audio rule, and caption
style. Shared BrandVoice protocol here keeps the renderer, publisher, and
virality gate brand-agnostic — they just ask the brand for what they need.

No visible link between brands or to Ominvo (brief: "12 identities protected
by zero brand link"). The sole exception is the covert cross-post of >10k
winners via src.crosspost.bot2_bridge, which reframes as commentary.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Literal, Protocol

Brand = Literal["viralclips", "gta6vault", "controversies"]
BRANDS: tuple[Brand, ...] = ("viralclips", "gta6vault", "controversies")

HookVariant = Literal["A", "B", "C"]
HOOK_VARIANTS: tuple[HookVariant, ...] = ("A", "B", "C")


@dataclass(frozen=True)
class HookSpec:
    """One of the 3 variants rendered per viral moment.

    - variant: A=shock, B=mystery hide-reveal, C=payoff-first
    - overlay_text: burned on first 1-2 seconds
    - overlay_style: 'shock' | 'mystery' | 'payoff' (styler maps to colors)
    - title: platform title / YT Shorts title (≤60 chars)
    - description: caption/description body (hashtags appended by publisher)
    - blur_first_moment: variant B only — blur viral frame
    - lead_with_viral_frame: variant C only — seek to viral frame for cold open
    """
    variant: HookVariant
    overlay_text: str
    overlay_style: Literal["shock", "mystery", "payoff"]
    title: str
    description: str
    blur_first_moment: bool = False
    lead_with_viral_frame: bool = False


class BrandVoice(Protocol):
    """Each brand package implements this."""
    brand: Brand

    def hook_variants(
        self,
        *,
        speaker: str,
        moment_summary: str,
        transcript_excerpt: str,
    ) -> list[HookSpec]:
        """Return exactly 3 HookSpec (A/B/C). Called once per approved moment."""
        ...


def load(brand: Brand) -> BrandVoice:
    """Lazy import — avoids circular refs with llm client at module import."""
    if brand == "viralclips":
        from .viralclips import hook_templates as m
        return m.VOICE
    if brand == "gta6vault":
        from .gta6vault import hook_templates as m
        return m.VOICE
    if brand == "controversies":
        from .controversies import hook_templates as m
        return m.VOICE
    raise ValueError(f"unknown brand: {brand}")
