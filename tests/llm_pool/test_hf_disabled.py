"""HuggingFace must be excluded from the chat pool after the Dec 18 drop.

Covers:
- HuggingFaceProvider.enabled() returns False by default even when keys load.
- pool._provider_pool() default list does not include 'huggingface'.
- Explicit opt-in via HUGGINGFACE_CHAT_ENABLED=1 restores it (regression guard).
"""
from __future__ import annotations


def test_hf_provider_disabled_by_default(monkeypatch):
    monkeypatch.delenv("HUGGINGFACE_CHAT_ENABLED", raising=False)
    # Populate the key pool so we isolate the explicit disable gate.
    monkeypatch.setenv("LLM_POOL_HUGGINGFACE_1", "hf_dummy_key_1234567890abcd")
    from shared.llm.providers.huggingface import HuggingFaceProvider

    p = HuggingFaceProvider()
    assert p.enabled() is False, "HF chat must be disabled by default"


def test_hf_not_in_default_provider_pool(monkeypatch):
    monkeypatch.delenv("HUGGINGFACE_CHAT_ENABLED", raising=False)
    from shared.llm import pool

    default = pool._provider_pool(preferred=None)
    assert "huggingface" not in default, (
        f"HF must not be in default rotation, got {default}"
    )


def test_hf_opt_in_via_env(monkeypatch):
    monkeypatch.setenv("HUGGINGFACE_CHAT_ENABLED", "1")
    monkeypatch.setenv("LLM_POOL_HUGGINGFACE_1", "hf_dummy_key_1234567890abcd")
    from shared.llm.providers.huggingface import HuggingFaceProvider

    p = HuggingFaceProvider()
    assert p.enabled() is True, "HUGGINGFACE_CHAT_ENABLED=1 must re-enable HF"
