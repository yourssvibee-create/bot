"""Ordered fallback router across LLM providers.

Reads `LLM_PROVIDER_ORDER` (default: groq,gemini,nvidia,openrouter), filters to
providers whose API key is set and not `TODO_pending`/empty, and attempts each
in order. A retryable `ProviderError` (429 / 5xx / empty / invalid JSON) moves
to the next provider; non-retryable raises immediately; exhausting the chain
raises `LLMExhaustedError`.

Every attempt is logged as one JSON line with: provider, role, model,
latency_ms, status (ok|error), usage/err detail.
"""
from __future__ import annotations

import time
from typing import Any, Type, TypeVar

from pydantic import BaseModel

from ..config import current_bot_id_or_none, get
from ..logging import get_logger
from . import key_pool
from .base import Provider, ProviderError
from .providers.cloudflare import CloudflareProvider
from .providers.cohere import CohereProvider
from .providers.gemini import GeminiProvider
from .providers.grok import GrokProvider
from .providers.groq import GroqProvider
from .providers.huggingface import HuggingFaceProvider
from .providers.nvidia import NvidiaProvider
from .providers.openrouter import OpenRouterProvider
from .providers.siliconflow import SiliconFlowProvider
from .providers.zai import ZaiProvider

T = TypeVar("T", bound=BaseModel)
log = get_logger("llm.router")

PROVIDER_REGISTRY: dict[str, type[Provider]] = {
    "groq": GroqProvider,
    "gemini": GeminiProvider,
    "nvidia": NvidiaProvider,
    "openrouter": OpenRouterProvider,
    "grok": GrokProvider,
    "cloudflare": CloudflareProvider,
    "cohere": CohereProvider,
    "huggingface": HuggingFaceProvider,
    "zai": ZaiProvider,
    "siliconflow": SiliconFlowProvider,
}


class LLMExhaustedError(RuntimeError):
    """All providers in the chain failed. `.attempts` lists each failure."""

    def __init__(self, attempts: list[dict[str, Any]]) -> None:
        self.attempts = attempts
        summary = " -> ".join(f"{a['provider']}:{a.get('err','?')[:80]}" for a in attempts)
        super().__init__(f"all LLM providers exhausted: {summary}")


def _provider_order(pool: list[str] | None = None,
                    seed: int | None = None) -> list[Provider]:
    """Build the enabled provider list.

    `pool` filters by provider name (subset of PROVIDER_REGISTRY keys); None
    means use `LLM_PROVIDER_ORDER` env default. `seed`, when given, rotates
    the enabled list by `seed % len(enabled)` so the same seed always picks
    the same primary while the fallback walk still runs after it.
    """
    if pool is None:
        raw = get("LLM_PROVIDER_ORDER", "groq,gemini,nvidia,grok,openrouter") or ""
        names = [n.strip() for n in raw.split(",") if n.strip()]
    else:
        names = [n for n in pool if n]
    out: list[Provider] = []
    for n in names:
        cls = PROVIDER_REGISTRY.get(n)
        if cls is None:
            log.warning("unknown_provider", extra={"name": n})
            continue
        p = cls()
        if not p.enabled():
            log.info("provider_disabled",
                     extra={"provider": p.name, "reason": "api_key_missing_or_placeholder"})
            continue
        out.append(p)
    if seed is not None and len(out) > 1:
        k = seed % len(out)
        out = out[k:] + out[:k]
    return out


async def _call(role: str, func_name: str, *args,
                pool: list[str] | None = None,
                seed: int | None = None,
                **kwargs):
    attempts: list[dict[str, Any]] = []
    providers = _provider_order(pool=pool, seed=seed)
    bot_id = current_bot_id_or_none() or "unknown"
    if not providers:
        raise LLMExhaustedError([{"provider": "none", "bot_id": bot_id,
                                  "err": "no providers enabled"}])

    for p in providers:
        model = p.model_for(role)
        base = {"bot_id": bot_id, "provider": p.name, "role": role, "model": model}
        # Walk this provider's key pool: up to pool-size attempts, bounded so a
        # pool with 100 cooling keys doesn't hog the retry budget. Each attempt
        # picks the next active key (round-robin) and penalizes on failure.
        max_keys = max(key_pool.total_count(p.name), 1)
        in_provider_retries = min(max_keys, 10)
        moved_on = False
        for retry in range(in_provider_retries):
            if not p.enabled():
                # Every key for this provider is cooling — move to next provider.
                attempts.append({**base, "err": "all keys cooling"})
                moved_on = True
                break
            t0 = time.perf_counter()
            try:
                result = await getattr(p, func_name)(*args, **kwargs)
                latency_ms = int((time.perf_counter() - t0) * 1000)
                log.info("llm_ok",
                         extra={**base, "latency_ms": latency_ms, "status": "ok",
                                "seed": seed, "key_retry": retry,
                                "pool_active": key_pool.active_count(p.name),
                                "pool_total": max_keys})
                # Phase-4: feed the shared pool telemetry so the nightly
                # analyzer sees calls made via the legacy draft/score_json
                # entry points too. Best-effort — never breaks the call.
                _record_pool_telemetry(bot_id=bot_id, task=role, provider=p.name,
                                       prompt=_first_prompt(args), latency_ms=latency_ms,
                                       success=True, error=None)
                return result, p.name
            except ProviderError as e:
                latency_ms = int((time.perf_counter() - t0) * 1000)
                log.warning("llm_err",
                            extra={**base, "latency_ms": latency_ms, "status": "error",
                                   "retryable": e.retryable, "key_retry": retry,
                                   "status_code": e.status_code, "err": str(e)[:300]})
                attempts.append({**base, "latency_ms": latency_ms,
                                 "status_code": e.status_code, "err": str(e)})
                if not e.retryable:
                    raise
                # Retryable: pool.penalize already fired inside the provider;
                # loop advances to the next key for this provider.
                continue
            except Exception as e:
                latency_ms = int((time.perf_counter() - t0) * 1000)
                log.warning("llm_unexpected",
                            extra={**base, "latency_ms": latency_ms, "status": "error",
                                   "err": str(e)[:300]})
                attempts.append({**base, "latency_ms": latency_ms, "err": str(e)})
                break   # unexpected — move on to next provider
        _ = moved_on  # silence linter; retained for log clarity

    # Record the final failure for telemetry.
    _record_pool_telemetry(bot_id=bot_id, task=role, provider="exhausted",
                           prompt=_first_prompt(args), latency_ms=0,
                           success=False, error="all providers exhausted")
    raise LLMExhaustedError(attempts)


def _first_prompt(args: tuple) -> str:
    """Pick the user-prompt string out of (system, user, ...) for hashing."""
    if len(args) >= 2 and isinstance(args[1], str):
        return args[1]
    if args and isinstance(args[0], str):
        return args[0]
    return ""


def _record_pool_telemetry(*, bot_id: str, task: str, provider: str,
                           prompt: str, latency_ms: int, success: bool,
                           error: str | None) -> None:
    """Best-effort: increment in-memory counter + write llm_usage row."""
    try:
        from . import pool_state, pool_db
        if success:
            pool_state.increment_calls(bot_id)
        pool_db.log_usage(bot_id=bot_id, task=task, provider=provider, key_idx=0,
                          prompt=prompt, latency_ms=latency_ms,
                          input_tokens=None, output_tokens=None,
                          success=success, error=error)
    except Exception:
        # Telemetry must never break a live LLM call.
        pass


def chat(system: str, user: str, *, model: str | None = None,
         max_tokens: int = 800, temperature: float = 0.7) -> str:
    """Sync one-shot completion via the pool. Returns raw text.

    Convenience wrapper for bots that aren't async-first. `model` is accepted
    but currently ignored — each provider uses its configured *_MODEL_DRAFT.
    """
    import asyncio
    _ = model  # reserved; model selection is per-provider today
    return asyncio.run(draft(system, user, temperature=temperature,
                             max_tokens=max_tokens))


async def draft(system: str, user: str, *, temperature: float = 0.7,
                max_tokens: int = 1600,
                seed: int | None = None,
                pool: list[str] | None = None) -> str:
    text, _provider = await _call("draft", "draft", system, user,
                                  temperature=temperature, max_tokens=max_tokens,
                                  seed=seed, pool=pool)
    return text


async def draft_attributed(system: str, user: str, *, temperature: float = 0.7,
                           max_tokens: int = 1600,
                           seed: int | None = None,
                           pool: list[str] | None = None) -> tuple[str, str]:
    """Same as draft() but returns (text, provider_name) for attribution."""
    return await _call("draft", "draft", system, user,
                       temperature=temperature, max_tokens=max_tokens,
                       seed=seed, pool=pool)


async def score_json(system: str, user: str, schema: Type[T], *,
                     temperature: float = 0.0, max_tokens: int = 1200,
                     seed: int | None = None,
                     pool: list[str] | None = None) -> T:
    result, _provider = await _call("score", "score_json", system, user, schema,
                                    temperature=temperature, max_tokens=max_tokens,
                                    seed=seed, pool=pool)
    return result
