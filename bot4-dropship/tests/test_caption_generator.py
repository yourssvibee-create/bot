"""Caption generator tests — platforms, shape, and gate integration."""
from __future__ import annotations

import asyncio

import pytest

from src.content.caption_generator import PLATFORMS, generate_for_platforms
from src.content.hook_generator import Hook, generate_six


_PRODUCT = {
    "title": "Grout Cleaner Gel",
    "outcome": "removes 3-year grime in 11 seconds",
    "pain": "bathroom grout looks brown no matter what you try",
    "use_case": "my downstairs bathroom I'd put off for a year",
}


@pytest.fixture
def hook() -> Hook:
    hooks = asyncio.run(generate_six(_PRODUCT, dry_run=True))
    return hooks[0]  # pain_visible


def test_generates_one_caption_per_platform(hook):
    caps = generate_for_platforms(hook, _PRODUCT)
    assert len(caps) == len(PLATFORMS)
    assert {c.platform for c in caps} == set(PLATFORMS)


def test_short_platforms_use_objection_handler(hook):
    caps = {c.platform: c for c in generate_for_platforms(hook, _PRODUCT)}
    for p in ("tiktok", "instagram", "youtube_shorts", "x", "threads"):
        assert "link in bio" in caps[p].body.lower()


def test_pinterest_title_under_40_chars(hook):
    caps = {c.platform: c for c in generate_for_platforms(hook, _PRODUCT)}
    assert len(caps["pinterest"].body) <= 40


def test_reddit_body_is_review_style(hook):
    caps = {c.platform: c for c in generate_for_platforms(hook, _PRODUCT)}
    body = caps["reddit"].body
    assert "Bought" in body
    assert "Happy to answer" in body
    # Link lives in a comment, not the body.
    assert "shop.ominvo.com" not in body


def test_fb_marketplace_includes_link_and_dm_ramp(hook):
    caps = {c.platform: c for c in generate_for_platforms(hook, _PRODUCT)}
    body = caps["facebook_marketplace"].body
    assert "shop.ominvo.com" in body
    assert "DM" in body


def test_unknown_platform_rejected(hook):
    with pytest.raises(ValueError):
        generate_for_platforms(hook, _PRODUCT, platforms=["linkedin"])


def test_all_captions_pass_shop_mode_gate_on_clean_input(hook):
    caps = generate_for_platforms(hook, _PRODUCT)
    for c in caps:
        assert c.is_clean, (c.platform, c.anti_pillar_findings)
