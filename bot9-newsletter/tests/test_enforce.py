"""Enforcer unit tests. No DB, no network."""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("BOT_ID", "bot9")
os.environ.setdefault("BOT9_PUBLISH_LIVE", "false")
os.environ.setdefault("BOT9_CANONICAL_BASE", "https://ominvo.com")

_ROOT = Path(__file__).resolve().parents[2]
_BOT = Path(__file__).resolve().parents[1]
for p in (str(_ROOT), str(_BOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

import pytest
from src.enforce import apply as enforce_apply
from src.enforce.canonical import canonical_for_slug, enforce_canonical
from src.enforce.inline_links import count_ominvo_links, ensure_inline_links


def test_canonical_rejects_bad_slug():
    with pytest.raises(ValueError):
        canonical_for_slug("Bad Slug")


def test_canonical_happy_path():
    assert canonical_for_slug("review-templates") == "https://ominvo.com/review-templates"


def test_canonical_tag_inserted_when_absent():
    res = enforce_canonical("<html><head></head><body>hi</body></html>", slug="x-y")
    assert res.was_corrected
    assert 'rel="canonical"' in res.html


def test_canonical_tag_replaced_when_present():
    html = '<html><head><link rel="canonical" href="https://other.com/x" /></head><body/></html>'
    res = enforce_canonical(html, slug="x-y")
    assert "https://ominvo.com/x-y" in res.html
    assert "other.com" not in res.html


def test_inline_links_injects_when_below_min():
    body = "# T\n\nOne link [Ominvo](https://ominvo.com) only.\n"
    new, lc = ensure_inline_links(body, seed=1)
    assert lc.ok
    assert lc.count >= 2
    assert count_ominvo_links(new) >= 2


def test_apply_refuses_empty_body():
    with pytest.raises(ValueError):
        enforce_apply("", slug="x", fmt="md")


def test_apply_md_flow():
    md = (
        "# Title\n\n"
        "[Ominvo review management](https://ominvo.com/review-management) "
        "and [the dashboard](https://ominvo.com/features/dashboard) help.\n"
    )
    payload = enforce_apply(md, slug="smoke", fmt="md")
    assert payload.canonical_url == "https://ominvo.com/smoke"
    assert payload.bio_included
    assert payload.inline_link_count >= 2
    assert "Written by the team at" in payload.body


def test_apply_html_flow():
    html = (
        "<html><head></head><body>"
        '<p><a href="https://ominvo.com">Ominvo</a> and '
        '<a href="https://ominvo.com/features/dashboard">dash</a></p>'
        "</body></html>"
    )
    payload = enforce_apply(html, slug="smoke", fmt="html")
    assert payload.canonical_inlined
    assert "https://ominvo.com/smoke" in payload.body
    assert "Written by the team at" in payload.body
