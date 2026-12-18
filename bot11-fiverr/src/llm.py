"""Bot 11 LLM router — thin shim over shared.llm.pool.

Historically this file did its own Groq + Gemini + OpenRouter calls with
direct reads of GROQ_API_KEY / BOT11_GEMINI_API_KEY / BOT11_OPENROUTER_API_KEY.
All of that now routes through `shared.llm.pool.call()` (provider
rotation, key pooling, caps, 8-worker budget gate).

Public API (Draft, LLMError, draft, vision) preserved so existing
callers in src/delivery/*, src/gig_builder/* don't change.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from shared.llm import (
    LLMCappedError,
    LLMHardCappedError,
    LLMWasteRejectedError,
    call as llm_call,
)
from shared.logging import get_logger

log = get_logger("bot11.llm")

BOT_ID = "bot11"


class LLMError(RuntimeError):
    pass


@dataclass
class Draft:
    text: str
    provider: str
    model: str


def _prompt(system: Optional[str], user: str) -> str:
    return f"{system}\n\n{user}" if system else user


def draft(prompt: str, *, system: Optional[str] = None,
          prefer: str = "groq",
          task: str = "gig_draft",
          max_tokens: int = 1200,
          temperature: float = 0.6) -> Draft:
    """Default route through the pool. `prefer` is forwarded as
    preferred_provider so gate / router can honour it."""
    try:
        resp = llm_call(
            bot_id=BOT_ID, task=task,
            prompt=_prompt(system, prompt),
            preferred_provider=prefer,
            max_tokens=max_tokens, temperature=temperature,
        )
    except (LLMCappedError, LLMHardCappedError, LLMWasteRejectedError) as e:
        log.warning("bot11 llm gated (%s): %s", task, e)
        raise LLMError(str(e)) from e
    except Exception as e:  # noqa: BLE001
        log.warning("bot11 llm failed (%s): %s", task, e)
        raise LLMError(str(e)) from e
    return Draft(text=resp.text, provider=resp.provider, model=resp.provider)


def vision(prompt: str, images: list[bytes], *,
           system: Optional[str] = None,
           task: str = "gig_vision") -> Draft:
    """Vision requests. The pool's text providers can't accept images; we
    fold a text summary of the image count into the prompt and let the
    router choose any available text provider. Real multimodal routing
    moves into `shared.llm` in a later pass — this preserves the public
    signature without regressing to a direct Gemini call."""
    augmented = f"[vision context: {len(images)} image(s) attached]\n\n{prompt}"
    return draft(augmented, system=system, prefer="gemini",
                 task=task, max_tokens=1200, temperature=0.4)
