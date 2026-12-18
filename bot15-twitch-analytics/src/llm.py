"""Bot 15 LLM router — thin shim over shared.llm.pool.

Historically this file did its own Groq + OpenRouter calls with a local
fallback loop and direct env reads. All of that now goes through
`shared.llm.pool.call()` (provider rotation, key pooling, caps, 8-worker
budget gate).

Public API (Draft, LLMError, draft) preserved for existing callers in
`src/pitch/personalizer.py`, `src/report/pdf_builder.py`,
`src/report/pdf_generator.py`.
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

log = get_logger("bot15.llm")

BOT_ID = "bot15"


class LLMError(RuntimeError):
    """Raised when the pool denies the call or every provider fails."""


@dataclass
class Draft:
    text: str
    provider: str
    model: str


def draft(prompt: str, *, prefer: str = "groq",
          task: str = "report_prose",
          max_tokens: int = 1600,
          temperature: float = 0.7) -> Draft:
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
        log.warning("bot15 llm gated: %s", e)
        raise LLMError(str(e)) from e
    except Exception as e:  # noqa: BLE001
        log.warning("bot15 llm failed: %s", e)
        raise LLMError(str(e)) from e
    return Draft(text=resp.text, provider=resp.provider, model=resp.provider)
