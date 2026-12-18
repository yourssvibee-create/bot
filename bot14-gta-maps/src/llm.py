"""Bot 14 LLM router — thin shim over shared.llm.pool.

Historically this file did its own Groq + OpenRouter calls with a local
fallback loop and direct env reads. All of that now goes through
`shared.llm.pool.call()`, which owns provider rotation, key pooling, caps
(calls + tokens) and the 8-worker budget gate.

The public API (`Draft`, `LLMError`, `draft()`) is preserved so existing
callers in `src/generator/metadata.py`, `src/pitch/*` don't need to
change signatures. Each caller can optionally pass `task=` for better
gate scoping.
"""
from __future__ import annotations

from dataclasses import dataclass

from shared.llm import (
    LLMCappedError,
    LLMHardCappedError,
    LLMWasteRejectedError,
    call as llm_call,
)
from shared.logging import get_logger

log = get_logger("bot14.llm")

BOT_ID = "bot14"


class LLMError(RuntimeError):
    """Raised when the pool denies the call or every provider fails."""


@dataclass
class Draft:
    text: str
    provider: str
    model: str


def draft(prompt: str, *, prefer: str = "groq",
          task: str = "pitch_draft",
          max_tokens: int = 1600,
          temperature: float = 0.7) -> Draft:
    """Generate text via the shared pool.

    `prefer` is forwarded to the gate as `preferred_provider` — kept as a
    kwarg so legacy callers stay source-compatible.
    """
    try:
        resp = llm_call(
            bot_id=BOT_ID,
            task=task,
            prompt=prompt,
            preferred_provider=prefer,
            max_tokens=max_tokens,
            temperature=temperature,
        )
    except (LLMCappedError, LLMHardCappedError, LLMWasteRejectedError) as e:
        log.warning("bot14 llm gated: %s", e)
        raise LLMError(str(e)) from e
    except Exception as e:  # noqa: BLE001 — surface any provider exhaustion
        log.warning("bot14 llm failed: %s", e)
        raise LLMError(str(e)) from e
    return Draft(text=resp.text, provider=resp.provider, model=resp.provider)
