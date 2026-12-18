"""bot5 script generator now routes through shared.llm.pool.

Both _llm and _llm_niche go through _pool_json -> llm_call. No real
pool / LLM is hit; we monkeypatch llm_call at the module boundary.
"""
from __future__ import annotations

from unittest.mock import patch

from shared.llm.pool import LLMResponse
from src.script import generator


_PAYLOAD = (
    '{"beats": ['
    '{"beat": "hook", "seconds": 3, "text": "wow"},'
    '{"beat": "promise", "seconds": 5, "text": "learn this"},'
    '{"beat": "payoff", "seconds": 35, "text": "here is why"},'
    '{"beat": "cta", "seconds": 5, "text": "follow"}]}'
)


def test_bot5_llm_routes_through_pool():
    captured = {}

    def fake_call(**kw):
        captured.update(kw)
        return LLMResponse(text=_PAYLOAD, provider="groq",
                           bot_id="bot5", task=kw["task"], latency_ms=5)

    with patch("src.script.generator.llm_call", side_effect=fake_call):
        s = generator.generate_script("ai news", fmt="short")

    assert captured["bot_id"] == "bot5"
    assert captured["task"] == "script_draft_short"
    assert "hook" in {b.beat for b in s.beats}


def test_bot5_llm_fallback_to_template_on_pool_failure():
    """If the pool raises, we fall through to the template path, not crash."""
    def bad_call(**kw):
        raise RuntimeError("all providers exhausted")

    with patch("src.script.generator.llm_call", side_effect=bad_call):
        s = generator.generate_script("ai news", fmt="short")
    # Template path still returns a usable Script.
    assert s.beats
    assert {b.beat for b in s.beats} == {"hook", "promise", "payoff", "cta"}
