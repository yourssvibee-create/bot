"""SiliconFlow must only accept free-tier models.

Non-free models must raise a non-retryable ProviderError BEFORE any network
call, so there's no chance of being billed via the paid endpoint.
"""
from __future__ import annotations

import pytest

from shared.llm.base import ProviderError
from shared.llm.providers.siliconflow import SiliconFlowProvider


def test_default_model_is_allowed(monkeypatch):
    monkeypatch.delenv("SILICONFLOW_MODEL_DRAFT", raising=False)
    monkeypatch.delenv("SILICONFLOW_MODEL_SCORE", raising=False)
    p = SiliconFlowProvider()
    m = p.model_for("draft")
    assert m in p.ALLOWED_MODELS
    assert m == p.DEFAULT_MODEL


def test_allowlist_covers_the_four_free_models():
    expected = {
        "Qwen/Qwen2.5-7B-Instruct",
        "Qwen/Qwen2-7B-Instruct",
        "deepseek-ai/DeepSeek-V2-Lite-Chat",
        "THUDM/glm-4-9b-chat",
    }
    assert SiliconFlowProvider.ALLOWED_MODELS == expected


@pytest.mark.parametrize("bad_model", [
    "deepseek-ai/DeepSeek-V3",
    "Qwen/Qwen2.5-72B-Instruct",
    "meta-llama/Llama-3.1-70B-Instruct",
    "anthropic/claude-3-opus",
])
def test_non_free_model_rejected(monkeypatch, bad_model):
    monkeypatch.setenv("SILICONFLOW_MODEL_DRAFT", bad_model)
    p = SiliconFlowProvider()
    with pytest.raises(ProviderError) as ei:
        p.model_for("draft")
    assert "free-tier allowlist" in str(ei.value)
    assert ei.value.retryable is False
