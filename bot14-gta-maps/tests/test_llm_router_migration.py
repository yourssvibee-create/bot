"""Verifies bot14/src/llm.py now routes via shared.llm.pool.call().

No real LLM is hit — we monkeypatch pool.call() and confirm the shim
forwards `bot_id`, `task`, `preferred_provider` and wraps the response
into the legacy Draft dataclass.
"""
from __future__ import annotations

from unittest.mock import patch

from shared.llm.pool import LLMResponse
from src import llm


def test_bot14_draft_routes_through_pool():
    captured = {}

    def fake_call(**kw):
        captured.update(kw)
        return LLMResponse(text="pitch ok", provider="groq",
                           bot_id=kw["bot_id"], task=kw["task"], latency_ms=5)

    with patch("src.llm.llm_call", side_effect=fake_call):
        d = llm.draft("test prompt", prefer="groq", task="creator_pitch")

    assert d.text == "pitch ok"
    assert d.provider == "groq"
    assert captured["bot_id"] == "bot14"
    assert captured["task"] == "creator_pitch"
    assert captured["preferred_provider"] == "groq"


def test_bot14_llm_error_on_pool_failure():
    import pytest

    def failing_call(**kw):
        raise RuntimeError("provider exhausted")

    with patch("src.llm.llm_call", side_effect=failing_call):
        with pytest.raises(llm.LLMError, match="provider exhausted"):
            llm.draft("x")
