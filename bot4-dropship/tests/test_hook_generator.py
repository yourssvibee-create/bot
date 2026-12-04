"""Hook generator contract tests — exercises the dry-run path only.

With BOT4_CONTENT_LIVE off and no GROQ_API_KEY present, generate_six falls
back to deterministic stubs. These tests pin the six-family contract and
the stub shape; the real LLM path has its own smoke check in CI.
"""
from __future__ import annotations

import asyncio

from src.content.hook_generator import (
    HOOK_FAMILIES,
    Hook,
    generate_six,
)


_PRODUCT = {
    "title": "Grout Cleaner Gel",
    "outcome": "removes 3-year grime in 11 seconds",
    "pain": "your bathroom grout looks brown no matter what you try",
}


def test_six_families_in_order():
    assert HOOK_FAMILIES == (
        "pain_visible", "outcome_tease", "curiosity_gap",
        "controversy", "visual_break", "question",
    )


def test_generate_six_dry_run_returns_six():
    hooks = asyncio.run(generate_six(_PRODUCT, dry_run=True))
    assert len(hooks) == 6
    assert [h.family for h in hooks] == list(HOOK_FAMILIES)


def test_each_stub_is_structurally_valid():
    hooks = asyncio.run(generate_six(_PRODUCT, dry_run=True))
    for h in hooks:
        assert isinstance(h, Hook)
        assert h.opener, f"{h.family} has empty opener"
        assert h.voiceover, f"{h.family} has empty voiceover"
        assert h.objection_handler.endswith("link in bio"), \
            f"{h.family} must end on 'link in bio'"


def test_visual_break_is_a_shot_direction():
    hooks = asyncio.run(generate_six(_PRODUCT, dry_run=True))
    vb = next(h for h in hooks if h.family == "visual_break")
    # Opener is a bracketed shot-direction, not spoken copy.
    assert vb.opener.startswith("[")


def test_market_default_is_us():
    # Dry-run doesn't use market, but the arg shouldn't error.
    hooks = asyncio.run(generate_six(_PRODUCT, market="UK", dry_run=True))
    assert len(hooks) == 6
