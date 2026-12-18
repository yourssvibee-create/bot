"""Bot 16 LLM router — thin shim over shared.llm.pool.

Historically this file did its own Groq (prose + JSON mode) + OpenRouter
calls with a local fallback loop and direct env reads. All of that now
goes through `shared.llm.pool.call()` (provider rotation, key pooling,
caps, 8-worker budget gate).

Public API (Draft, LLMError, draft, score_json) preserved for existing
callers in `src/metadata/*.py`, `src/score/scorer.py`.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from shared.llm import (
    LLMCappedError,
    LLMHardCappedError,
    LLMWasteRejectedError,
    call as llm_call,
)
from shared.logging import get_logger

log = get_logger("bot16.llm")

BOT_ID = "bot16"


class LLMError(RuntimeError):
    """Raised when the pool denies the call or every provider fails."""


@dataclass
class Draft:
    text: str
    provider: str
    model: str


def draft(prompt: str, *, prefer: str = "groq",
          task: str = "track_metadata",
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
        log.warning("bot16 llm gated: %s", e)
        raise LLMError(str(e)) from e
    except Exception as e:  # noqa: BLE001
        log.warning("bot16 llm failed: %s", e)
        raise LLMError(str(e)) from e
    return Draft(text=resp.text, provider=resp.provider, model=resp.provider)


def score_json(prompt: str, *, task: str = "track_score",
               max_tokens: int = 1200) -> dict[str, Any]:
    """JSON-mode scoring. Prompt must instruct the model to return JSON.

    We keep this entry point because callers (meta_gen.py, scorer.py)
    rely on getting a dict back; the pool itself returns raw text, so
    we json.loads here and raise LLMError on parse failure.
    """
    draft_resp = draft(
        prompt + "\n\nReturn ONLY valid JSON. No prose, no backticks.",
        task=task,
        temperature=0.3,
        max_tokens=max_tokens,
    )
    raw = draft_resp.text.strip()
    # Tolerate ```json fences around the payload.
    if raw.startswith("```"):
        raw = raw.strip("`")
        if raw.lower().startswith("json"):
            raw = raw[4:].lstrip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise LLMError(f"pool returned non-json: {raw[:200]}") from e
