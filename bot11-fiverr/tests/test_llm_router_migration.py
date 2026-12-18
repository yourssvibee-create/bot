"""bot11/src/llm.py now routes through shared.llm.pool.call().

No real LLM is hit; we monkeypatch llm_call and confirm the shim
forwards bot_id, task, preferred_provider and wraps LLMResponse into
the legacy Draft dataclass.
"""
from __future__ import annotations

from unittest.mock import patch

from shared.llm.pool import LLMResponse
from src import llm


def test_bot11_draft_routes_through_pool():
    captured = {}

    def fake_call(**kw):
        captured.update(kw)
        return LLMResponse(text="gig copy", provider="groq",
                           bot_id=kw["bot_id"], task=kw["task"], latency_ms=5)

    with patch("src.llm.llm_call", side_effect=fake_call):
        d = llm.draft("write a gig description", system="pro tone",
                      prefer="groq", task="gig_description")

    assert d.text == "gig copy"
    assert d.provider == "groq"
    assert captured["bot_id"] == "bot11"
    assert captured["task"] == "gig_description"
    assert captured["preferred_provider"] == "groq"
    # system is prepended to prompt
    assert "pro tone" in captured["prompt"]
    assert "gig description" in captured["prompt"]


def test_bot11_vision_routes_through_draft():
    captured = {}

    def fake_call(**kw):
        captured.update(kw)
        return LLMResponse(text="described", provider="gemini",
                           bot_id=kw["bot_id"], task=kw["task"], latency_ms=5)

    with patch("src.llm.llm_call", side_effect=fake_call):
        d = llm.vision("describe this mockup", images=[b"fake-img1", b"fake-img2"])

    assert d.text == "described"
    assert captured["preferred_provider"] == "gemini"
    assert captured["task"] == "gig_vision"
    assert "2 image(s) attached" in captured["prompt"]
