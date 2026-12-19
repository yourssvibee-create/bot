"""Bot 2 cutover to shared.social telemetry (Dec 18 Part 3).

Verifies that every bot2 post attempt — API or Playwright — flows through
``shared.social.db.log_post`` with ``bot_id="bot2"``, the shared
rate-limiter records the request, and ``social_account_registry`` is
upserted on success. Also pins the X API-disabled behavior.
"""
from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
BOT2 = ROOT / "bot2-social-factory"
for p in (str(ROOT), str(BOT2)):
    if p not in sys.path:
        sys.path.insert(0, p)


THIRTEEN_PLATFORMS = [
    "bluesky", "facebook", "instagram", "linkedin", "medium",
    "nextdoor", "pinterest", "producthunt", "quora", "reddit",
    "threads", "tiktok", "youtube",
]


@pytest.fixture
def captured(monkeypatch):
    """Capture shared.social.db + state writes without hitting Supabase."""
    calls: dict[str, list] = {
        "log_post": [], "upsert_account": [], "mark_post_success": [],
        "record_request": [], "record_post": [], "record_success": [],
        "record_failure": [], "can_request": [], "can_post": [],
    }
    import shared.social.db as sdb
    import shared.social.state as sst

    def _log_post(**kw): calls["log_post"].append(kw)
    def _upsert(**kw): calls["upsert_account"].append(kw)
    def _mark(a, b): calls["mark_post_success"].append((a, b))
    def _record_req(a, b): calls["record_request"].append((a, b))
    def _record_post(a, b): calls["record_post"].append((a, b))
    def _record_ok(a, b): calls["record_success"].append((a, b))
    def _record_fail(a, b, **kw): calls["record_failure"].append((a, b))
    def _can_req(a, b, **kw):
        calls["can_request"].append((a, b)); return (True, "")
    def _can_post(a, b, **kw):
        calls["can_post"].append((a, b)); return (True, "")

    monkeypatch.setattr(sdb, "log_post", _log_post)
    monkeypatch.setattr(sdb, "upsert_account", _upsert)
    monkeypatch.setattr(sdb, "mark_post_success", _mark)
    monkeypatch.setattr(sst, "record_request", _record_req)
    monkeypatch.setattr(sst, "record_post", _record_post)
    monkeypatch.setattr(sst, "record_success", _record_ok)
    monkeypatch.setattr(sst, "record_failure", _record_fail)
    monkeypatch.setattr(sst, "can_request", _can_req)
    monkeypatch.setattr(sst, "can_post", _can_post)
    return calls


@pytest.mark.parametrize("platform", THIRTEEN_PLATFORMS)
def test_each_platform_bridges_telemetry(platform, captured):
    """A successful post on each platform lands in social_post_log w/ bot_id=bot2."""
    from src import shared_social_bridge as bridge

    bridge.preflight(platform)
    bridge.log_attempt(
        platform=platform, method="playwright",
        success=True, post_id="pid123", external_url=f"https://{platform}/x",
        error_code=None, error_msg=None, latency_ms=42,
        payload={"caption": "hi"},
    )

    posts = [c for c in captured["log_post"] if c["platform"] == platform]
    assert len(posts) == 1
    row = posts[0]
    assert row["bot_id"] == "bot2"
    assert row["success"] is True
    assert row["action"].startswith("post:")

    assert (bridge.BOT_ID, platform) in captured["record_request"]
    assert (bridge.BOT_ID, platform) in captured["record_post"]
    upserts = [c for c in captured["upsert_account"] if c["platform"] == platform]
    assert len(upserts) == 1
    assert upserts[0]["bot_id"] == "bot2"


def test_rate_limiter_blocks_when_shared_pool_says_no(monkeypatch, captured):
    import shared.social.state as sst
    monkeypatch.setattr(
        sst, "can_request",
        lambda *a, **k: (False, "rpm_exceeded (10/min)"),
    )
    from src import shared_social_bridge as bridge
    ok, reason = bridge.preflight("tiktok")
    assert ok is False
    assert "rpm_exceeded" in reason


def test_failure_records_failure_state(captured):
    from src import shared_social_bridge as bridge
    bridge.log_attempt(
        platform="reddit", method="playwright",
        success=False, post_id=None, external_url=None,
        error_code="auth", error_msg="bad password",
        latency_ms=100, payload={},
    )
    assert ("bot2", "reddit") in captured["record_failure"]
    # No upsert / mark_post_success on failure
    assert not any(c["platform"] == "reddit" for c in captured["upsert_account"])


def test_db_failure_buffers_to_disk(monkeypatch, tmp_path):
    """If shared.social.db.log_post raises, row lands in the local JSONL buffer."""
    import shared.social.db as sdb

    def boom(**kw): raise RuntimeError("supabase down")
    monkeypatch.setattr(sdb, "log_post", boom)

    from src import shared_social_bridge as bridge
    buf = tmp_path / "social_post_buffer.jsonl"
    monkeypatch.setattr(bridge, "_BUFFER_PATH", buf)

    bridge.log_attempt(
        platform="x", method="playwright",
        success=True, post_id="t1", external_url="https://x.com/i/status/1",
        error_code=None, error_msg=None, latency_ms=1, payload={},
    )
    assert buf.exists()
    data = buf.read_text(encoding="utf-8").strip()
    assert '"platform": "x"' in data
    assert '"bot_id": "bot2"' in data


def test_x_api_mode_disabled():
    from shared.social.providers.x import X
    from shared.social.base import SocialError

    assert X.is_api_mode_enabled() is False
    with pytest.raises(SocialError) as ei:
        X().post(bot_id="bot2", text="hi")
    assert ei.value.code == "x_api_disabled"


def test_x_api_adapter_falls_back_to_playwright():
    """Bot 2's XAPIAdapter.post must raise APINotRegisteredError."""
    from src.api_adapters.x import XAPIAdapter
    from src.api_adapters import APINotRegisteredError
    from src.base_adapter import PostContent

    adapter = XAPIAdapter(dry_run=True)
    with pytest.raises(APINotRegisteredError):
        asyncio.run(adapter.login())
    with pytest.raises(APINotRegisteredError):
        asyncio.run(adapter.post(PostContent("tweet", "hi", [])))


def test_env_handle_resolution(monkeypatch):
    from src import shared_social_bridge as bridge
    monkeypatch.setenv("X_USERNAME", "omin_vo")
    monkeypatch.setenv("TIKTOK_USERNAME", "ominvo")
    assert bridge._env_handle("x") == "omin_vo"
    assert bridge._env_handle("tiktok") == "ominvo"
    monkeypatch.delenv("UNKNOWN_HANDLE", raising=False)
    assert bridge._env_handle("nonexistent") is None
