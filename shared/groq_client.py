"""DEPRECATED: single-provider Groq client.

Kept because older bots in this monorepo still import it. New code should use
`shared.llm.draft` / `shared.llm.score_json`, which wrap this + Gemini +
NVIDIA + OpenRouter in an ordered fallback chain. Migrate on your next pass
through a bot and delete these imports.
"""
from __future__ import annotations

import asyncio
import json
import warnings as _w
from typing import Any, Type, TypeVar

_w.warn(
    "shared.groq_client is deprecated — use shared.llm.draft / shared.llm.score_json",
    DeprecationWarning, stacklevel=2,
)

import httpx
from pydantic import BaseModel, ValidationError
from tenacity import (
    AsyncRetrying,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from .config import get
from .logging import get_logger

log = get_logger("groq")

MODEL_DRAFT = "openai/gpt-oss-120b"
MODEL_SCORE = "openai/gpt-oss-20b"

_BASE = "https://api.groq.com/openai/v1/chat/completions"
T = TypeVar("T", bound=BaseModel)


class GroqRateLimit(Exception):
    pass


class GroqError(Exception):
    pass


def _headers() -> dict[str, str]:
    key = get("GROQ_API_KEY", required=True)
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


async def _call(payload: dict[str, Any], timeout: float = 60.0) -> dict[str, Any]:
    async for attempt in AsyncRetrying(
        stop=stop_after_attempt(5),
        wait=wait_exponential(multiplier=1.5, min=2, max=30),
        retry=retry_if_exception_type(GroqRateLimit),
        reraise=True,
    ):
        with attempt:
            async with httpx.AsyncClient(timeout=timeout) as client:
                resp = await client.post(_BASE, headers=_headers(), json=payload)
            if resp.status_code == 429:
                retry_after = float(resp.headers.get("retry-after", "2"))
                log.warning("groq_rate_limited", extra={"retry_after": retry_after})
                await asyncio.sleep(retry_after)
                raise GroqRateLimit("429")
            if resp.status_code >= 400:
                raise GroqError(f"groq {resp.status_code}: {resp.text[:400]}")
            return resp.json()
    raise GroqError("exhausted retries")


async def draft(
    system: str,
    user: str,
    *,
    temperature: float = 0.7,
    max_tokens: int = 1200,
    reasoning_effort: str = "low",
) -> str:
    """Return free-form text from the draft model.

    gpt-oss-* on Groq is a reasoning model; without `reasoning_effort=low` the
    model spends every token on its chain-of-thought and emits empty content.
    """
    payload = {
        "model": MODEL_DRAFT,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "reasoning_effort": reasoning_effort,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    data = await _call(payload)
    return (data["choices"][0]["message"].get("content") or "").strip()


async def score_json(
    system: str,
    user: str,
    schema: Type[T],
    *,
    temperature: float = 0.0,
    max_tokens: int = 1200,
    reasoning_effort: str = "low",
) -> T:
    """Call the score model in JSON mode and validate against `schema`."""
    payload = {
        "model": MODEL_SCORE,
        "temperature": temperature,
        "max_tokens": max_tokens,
        "reasoning_effort": reasoning_effort,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    }
    data = await _call(payload)
    content = data["choices"][0]["message"].get("content") or ""
    try:
        obj = json.loads(content)
        return schema.model_validate(obj)
    except (json.JSONDecodeError, ValidationError) as e:
        raise GroqError(f"invalid json/schema: {e}; raw={content[:400]}")


# ---------------------------------------------------------------------------
# Pool-routed JSON completion (replaces the direct Groq reads that bot3 and
# bot4 used to do under this name). Signature preserved: returns a dict or
# None so existing callers keep their template-fallback branch.
# ---------------------------------------------------------------------------

def complete_json(prompt: str, *, max_tokens: int = 1200,
                  task: str | None = None,
                  temperature: float = 0.3) -> dict | None:
    """JSON-mode completion through shared.llm.pool.call().

    bot3 (src/content|f5bot|pricing|publish|research|scoring) and bot4
    (src/copy, src/scoring/legal) all import this name and expect either
    a parsed dict or None (template fallback) back. We route through the
    budget gate using the calling bot's id (from BOT_ID env), so every
    one of those sites is now gated without touching each file.

    If the pool denies / rejects / returns non-JSON, we return None so the
    caller's existing fallback path runs.
    """
    try:
        # Lazy import — avoid a shared.llm import cycle at module load.
        # Reference pool.call via the module (not `from .llm import call`) so
        # unit-test monkeypatches on `shared.llm.pool.call` take effect.
        from .config import current_bot_id_or_none
        from .llm import pool as _pool
        from .llm.pool import (
            LLMCappedError,
            LLMHardCappedError,
            LLMWasteRejectedError,
        )
    except Exception as e:  # noqa: BLE001
        log.warning("complete_json: pool import failed: %s", str(e)[:200])
        return None

    bot_id = current_bot_id_or_none() or "shared"
    try:
        resp = _pool.call(bot_id=bot_id,
                          task=task or "complete_json",
                          prompt=prompt,
                          max_tokens=max_tokens,
                          temperature=temperature)
    except (LLMCappedError, LLMHardCappedError, LLMWasteRejectedError) as e:
        log.warning("complete_json gated: %s", str(e)[:200])
        return None
    except Exception as e:  # noqa: BLE001
        log.warning("complete_json failed: %s", str(e)[:200])
        return None

    raw = (resp.text or "").strip()
    # Tolerate ```json fences
    if raw.startswith("```"):
        raw = raw.strip("`").lstrip()
        if raw.lower().startswith("json"):
            raw = raw[4:].lstrip()
    try:
        obj = json.loads(raw)
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        log.warning("complete_json: non-json response: %s", raw[:200])
        return None
