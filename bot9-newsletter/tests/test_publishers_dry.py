"""Verify every publisher short-circuits to a safe dry-run while
BOT9_PUBLISH_LIVE=false. No DB, no network.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("BOT_ID", "bot9")
os.environ["BOT9_PUBLISH_LIVE"] = "false"
os.environ.setdefault("BOT9_CANONICAL_BASE", "https://ominvo.com")

_ROOT = Path(__file__).resolve().parents[2]
_BOT = Path(__file__).resolve().parents[1]
for p in (str(_ROOT), str(_BOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import pytest
from src.publishers import PRIMARY, REPUBLISH, REPUBLISH_PLATFORMS


BODY = (
    "# How SMBs win Google reviews\n\n"
    "Try [Ominvo review management](https://ominvo.com/review-management) "
    "and the [local SEO reporting](https://ominvo.com/features/local-seo).\n"
)
EDITION = {"id": 1, "slug": "how-smbs-win", "title": "How SMBs win"}


@pytest.mark.parametrize("name", list(PRIMARY.keys()) + list(REPUBLISH.keys()))
def test_publisher_dry_run_safe(name):
    pub = PRIMARY.get(name) or REPUBLISH[name]
    r = pub.publish(edition=EDITION, body_md=BODY)
    assert r.ok, f"{name} dry-run should report ok=True (got error={r.error})"
    assert r.dry_run, f"{name} must be dry_run while BOT9_PUBLISH_LIVE=false"
    assert r.canonical_set, f"{name} must mark canonical_set=True after enforcement"
    assert r.bio_included
    assert r.inline_link_count >= 2


def test_ten_republish_platforms():
    assert len(REPUBLISH_PLATFORMS) == 10
    for p in ("medium", "wordpress", "blogger", "devto", "hashnode",
              "notion", "tumblr", "mirror", "linkedin_articles", "substack"):
        assert p in REPUBLISH_PLATFORMS
