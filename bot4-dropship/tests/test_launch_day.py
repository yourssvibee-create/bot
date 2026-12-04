"""Launch-day scheduler contract tests — matches the brief's §Platform table."""
from __future__ import annotations

import asyncio
from datetime import datetime, timezone

import pytest

from src.content.hook_generator import generate_six
from src.scheduler.launch_day import plan_launch_day, summary_counts


_PRODUCT = {
    "title": "Grout Cleaner Gel",
    "outcome": "removes 3-year grime in 11 seconds",
    "pain": "bathroom grout looks brown no matter what you try",
}


def _hooks():
    return asyncio.run(generate_six(_PRODUCT, dry_run=True))


def test_counts_match_brief_table():
    plan = plan_launch_day(_hooks(), start=datetime(2026, 12, 4, tzinfo=timezone.utc))
    counts = summary_counts(plan)
    # From the brief §Platform table.
    assert counts == {
        "tiktok": 6,
        "instagram": 6,
        "youtube_shorts": 3,
        "pinterest": 15,
        "reddit": 1,
        "facebook_marketplace": 8,
        "x": 1,
        "threads": 2,
    }


def test_total_posts_is_42():
    # 6 + 6 + 3 + 15 + 1 + 8 + 1 + 2 = 42.
    assert len(plan_launch_day(_hooks())) == 42


def test_tiktok_staggered_two_hours():
    plan = plan_launch_day(_hooks(), start=datetime(2026, 12, 4, tzinfo=timezone.utc))
    tt = sorted((p for p in plan if p.platform == "tiktok"), key=lambda p: p.scheduled_at)
    deltas = [(tt[i + 1].scheduled_at - tt[i].scheduled_at).total_seconds() / 3600
              for i in range(len(tt) - 1)]
    assert all(abs(d - 2.0) < 1e-6 for d in deltas)


def test_facebook_eight_cities_covered():
    plan = plan_launch_day(_hooks())
    fb = [p for p in plan if p.platform == "facebook_marketplace"]
    cities = {p.extra["city"] for p in fb}
    assert len(cities) == 8
    # US / CA split per brief: 5 US + 3 CA.
    us = {c for c in cities if any(c.endswith(s) for s in (
        ", NY", ", CA", ", IL", ", TX", ", AZ"))}
    ca = {c for c in cities if any(c.endswith(s) for s in (
        ", ON", ", BC", ", QC"))}
    assert len(us) == 5
    assert len(ca) == 3


def test_pinterest_span_under_48_hours():
    plan = plan_launch_day(_hooks(), start=datetime(2026, 12, 4, tzinfo=timezone.utc))
    pin = sorted((p for p in plan if p.platform == "pinterest"), key=lambda p: p.scheduled_at)
    span_hours = (pin[-1].scheduled_at - pin[0].scheduled_at).total_seconds() / 3600
    assert span_hours <= 48.0 + 1e-6


def test_x_single_post():
    plan = plan_launch_day(_hooks())
    assert sum(1 for p in plan if p.platform == "x") == 1


def test_reddit_uses_buy_sell_sub():
    plan = plan_launch_day(_hooks())
    r = [p for p in plan if p.platform == "reddit"][0]
    assert r.extra["sub"].startswith("r/")


def test_wrong_hook_count_raises():
    with pytest.raises(ValueError):
        plan_launch_day(_hooks()[:3])
