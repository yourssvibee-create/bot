"""Verify shared.groq_client.complete_json routes through shared.llm.pool.call.

bot3 and bot4 have ~11 call sites importing complete_json from
shared.groq_client. Prior to this migration complete_json didn't exist
anywhere (callers always hit the template fallback). Now it routes
through the budget gate using the calling bot's BOT_ID.
"""
from __future__ import annotations

from unittest.mock import patch

from shared.llm.pool import LLMResponse


def test_complete_json_routes_through_pool():
    import shared.groq_client as gc

    captured = {}

    def fake_call(**kw):
        captured.update(kw)
        return LLMResponse(text='{"ok": true, "items": [1, 2, 3]}',
                           provider="stub",
                           bot_id=kw["bot_id"], task=kw["task"], latency_ms=5)

    with patch("shared.llm.pool.call", side_effect=fake_call):
        out = gc.complete_json("return something as json", max_tokens=500,
                               task="content_generation")

    assert out == {"ok": True, "items": [1, 2, 3]}
    assert captured["task"] == "content_generation"
    assert captured["max_tokens"] == 500


def test_complete_json_returns_none_on_gate_denial():
    """If the pool raises a gate error, complete_json swallows it and
    returns None so the caller's existing template fallback runs."""
    import shared.groq_client as gc
    from shared.llm.pool import LLMWasteRejectedError

    def denied_call(**kw):
        raise LLMWasteRejectedError("bot3", "redundant spam")

    with patch("shared.llm.pool.call", side_effect=denied_call):
        out = gc.complete_json("x", max_tokens=100)

    assert out is None


def test_complete_json_returns_none_on_non_json():
    import shared.groq_client as gc

    def fake_call(**kw):
        return LLMResponse(text="this is just prose, not JSON",
                           provider="stub",
                           bot_id=kw["bot_id"], task=kw["task"], latency_ms=5)

    with patch("shared.llm.pool.call", side_effect=fake_call):
        out = gc.complete_json("x", max_tokens=100)

    assert out is None


def test_complete_json_strips_json_fences():
    import shared.groq_client as gc

    def fake_call(**kw):
        return LLMResponse(text='```json\n{"x": 1}\n```',
                           provider="stub",
                           bot_id=kw["bot_id"], task=kw["task"], latency_ms=5)

    with patch("shared.llm.pool.call", side_effect=fake_call):
        out = gc.complete_json("x", max_tokens=100)

    assert out == {"x": 1}
