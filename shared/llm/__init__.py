"""Multi-provider LLM facade.

Two entry points:

    # NEW (Phase 2+): cap-aware, worker-gated pool
    from shared.llm import call as llm_call
    result = llm_call(bot_id="bot1", task="hook_gen", prompt="...")

    # legacy (still works for bot1/bot2 until Phase 4 migration)
    from shared.llm import draft, score_json, LLMExhaustedError

Both traverse the same provider registry; the new `call()` adds soft/hard caps,
the 4-worker override gate, dedupe cache, and Supabase telemetry.
"""
from .pool import (
    LLMCappedError,
    LLMHardCappedError,
    LLMOverrideRateLimitedError,
    LLMResponse,
    LLMWasteRejectedError,
    acall,
    call,
)
from .router import LLMExhaustedError, chat, draft, draft_attributed, score_json

__all__ = [
    # new
    "call", "acall", "LLMResponse",
    "LLMCappedError", "LLMHardCappedError",
    "LLMWasteRejectedError", "LLMOverrideRateLimitedError",
    # legacy / convenience
    "draft", "draft_attributed", "score_json", "chat", "LLMExhaustedError",
]
