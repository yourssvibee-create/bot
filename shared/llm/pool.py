"""Shared LLM pool orchestrator — the new top-level call() entry point.

Soft-cap / 4-worker-override-gate / hard-cap enforcement around the existing
router. Phase-4 bots migrate off `shared.llm.draft/score_json` to:

    from shared.llm import call as llm_call
    result = llm_call(bot_id="bot1", task="hook_gen", prompt="...")

The function is sync for the convenience of bot code (most bots are sync);
it bridges to the async router with asyncio.run(). If called from inside an
event loop, pass retry via pool.acall() instead.

Reads /.env.pool (shared pool keys) on first import, without overriding any
already-loaded per-bot values.
"""
from __future__ import annotations

import asyncio
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv

from ..logging import get_logger
from . import key_pool, pool_db, pool_state, workers
from .router import PROVIDER_REGISTRY, _call as router_call, LLMExhaustedError

log = get_logger("llm.pool")

# ---- load /.env.pool once on import ----
_POOL_ENV = Path(__file__).resolve().parents[2] / ".env.pool"
if _POOL_ENV.exists():
    load_dotenv(_POOL_ENV, override=False)
    log.info("env_pool_loaded", extra={"path": str(_POOL_ENV)})
else:
    log.warning("env_pool_missing", extra={"expected": str(_POOL_ENV)})


class LLMCappedError(RuntimeError):
    """Raised when a bot hits its soft cap and the call is denied without retry."""


class LLMHardCappedError(RuntimeError):
    """Raised when even with override, the hard cap would be exceeded."""


class LLMWasteRejectedError(RuntimeError):
    """Raised when the 4-worker gate rejects an override."""

    def __init__(self, bot_id: str, reason: str) -> None:
        super().__init__(f"{bot_id}: override rejected — {reason}")
        self.reason = reason


class LLMOverrideRateLimitedError(RuntimeError):
    """Raised when a bot has used its hourly override budget."""


@dataclass
class LLMResponse:
    text: str
    provider: str
    bot_id: str
    task: str
    latency_ms: int
    served_from_cache: bool = False
    override_used: bool = False
    verdicts: list[dict[str, Any]] = field(default_factory=list)


# ---- cap helpers ----

def _soft_cap(bot_id: str) -> int:
    v = os.environ.get(f"{bot_id.upper()}_LLM_SOFT_CAP")
    return int(v) if v and v.isdigit() else 1500


def _hard_cap(bot_id: str) -> int:
    v = os.environ.get(f"{bot_id.upper()}_LLM_HARD_CAP")
    return int(v) if v and v.isdigit() else 20000


def _override_rate_limit(bot_id: str) -> int:
    v = os.environ.get(f"{bot_id.upper()}_LLM_OVERRIDE_RATE_LIMIT")
    return int(v) if v and v.isdigit() else 5


def _preferred_provider(bot_id: str) -> str | None:
    v = os.environ.get(f"{bot_id.upper()}_PREFERRED_PROVIDER", "").strip().lower()
    return v or None


# ---- provider selection ----

def _provider_pool(preferred: str | None) -> list[str]:
    """Order: preferred first (if set and known), then default priority order."""
    default = ["gemini", "groq", "cloudflare", "openrouter", "cohere",
               "nvidia", "huggingface", "zai", "siliconflow"]
    default = [p for p in default if p in PROVIDER_REGISTRY]
    if preferred and preferred in PROVIDER_REGISTRY:
        return [preferred] + [p for p in default if p != preferred]
    return default


# ---- 4-worker gate ----

def _run_worker_gate(bot_id: str, task: str, prompt: str,
                     retry_reason: str) -> list[dict[str, Any]]:
    verdicts: list[dict[str, Any]] = []
    v1 = workers.spec_fit(bot_id, task)
    verdicts.append(v1)
    v2 = workers.redundancy(bot_id, task, prompt)
    verdicts.append(v2)
    v3 = workers.pool_health(bot_id, task, prompt)
    verdicts.append(v3)
    # Worker 4 only runs if 1-3 all pass (cheap guard).
    if v1["passed"] and v2["passed"] and v3["passed"]:
        v4 = workers.output_utility(bot_id, task, prompt, retry_reason=retry_reason)
        verdicts.append(v4)
    else:
        verdicts.append({"worker": "output_utility", "verdict": "SKIPPED",
                         "reason": "earlier worker failed", "passed": False,
                         "utility": None})
    return verdicts


# ---- core call ----

async def _serve(bot_id: str, task: str, prompt: str,
                 preferred: str | None, temperature: float,
                 max_tokens: int) -> tuple[str, str, int]:
    pool = _provider_pool(preferred)
    pool = [p for p in pool if not pool_state.provider_tripped(p)]
    t0 = time.perf_counter()
    text, prov = await router_call("draft", "draft",
                                   f"You are {bot_id}, task={task}.",
                                   prompt,
                                   temperature=temperature,
                                   max_tokens=max_tokens,
                                   pool=pool)
    latency = int((time.perf_counter() - t0) * 1000)
    # Remember for dedupe worker
    pool_state.remember_prompt(bot_id, prompt, text)
    pool_state.increment_calls(bot_id)
    return text, prov, latency


async def acall(bot_id: str, task: str, prompt: str, *,
                retry: bool = False, retry_reason: str | None = None,
                preferred_provider: str | None = None,
                temperature: float = 0.7, max_tokens: int = 1600) -> LLMResponse:
    """Async variant. See call() for semantics."""
    preferred = (preferred_provider or _preferred_provider(bot_id))
    today = pool_state.today_calls(bot_id)
    soft, hard = _soft_cap(bot_id), _hard_cap(bot_id)

    # ---- under soft cap: serve, no gate ----
    if today < soft and not retry:
        text, prov, latency = await _serve(bot_id, task, prompt, preferred,
                                           temperature, max_tokens)
        pool_db.log_usage(bot_id=bot_id, task=task, provider=prov, key_idx=0,
                          prompt=prompt, latency_ms=latency,
                          input_tokens=None, output_tokens=None, success=True)
        return LLMResponse(text=text, provider=prov, bot_id=bot_id, task=task,
                           latency_ms=latency)

    # ---- over soft cap, not retry: deny ----
    if not retry:
        pool_db.log_usage(bot_id=bot_id, task=task, provider="none", key_idx=-1,
                          prompt=prompt, latency_ms=0,
                          input_tokens=None, output_tokens=None,
                          success=False, error="soft_cap_reached")
        raise LLMCappedError(f"{bot_id} soft cap {soft} reached; retry=True to review")

    # ---- retry: override rate-limit check ----
    if pool_state.override_rate_last_hour(bot_id) >= _override_rate_limit(bot_id):
        raise LLMOverrideRateLimitedError(
            f"{bot_id} over hourly override rate ({_override_rate_limit(bot_id)}/hr)")

    # ---- run 4-worker gate ----
    verdicts = _run_worker_gate(bot_id, task, prompt, retry_reason or "")
    all_passed = all(v.get("passed") for v in verdicts)

    if not all_passed:
        # If worker2 flagged a near-dup and has a cached response, serve it.
        w2 = verdicts[1]
        if w2.get("cached_response"):
            pool_db.log_override_decision(bot_id=bot_id, task=task, prompt=prompt,
                                          retry_reason=retry_reason,
                                          verdicts=verdicts,
                                          final="SERVED_FROM_CACHE", served=True)
            return LLMResponse(text=w2["cached_response"], provider="cache",
                               bot_id=bot_id, task=task, latency_ms=0,
                               served_from_cache=True, verdicts=verdicts)
        failing = next(v for v in verdicts if not v.get("passed"))
        pool_db.log_override_decision(bot_id=bot_id, task=task, prompt=prompt,
                                      retry_reason=retry_reason,
                                      verdicts=verdicts,
                                      final="WORKER_REJECTED", served=False)
        raise LLMWasteRejectedError(bot_id, failing.get("reason") or failing.get("worker"))

    # All 4 passed — check hard cap
    if today >= hard:
        pool_db.log_override_decision(bot_id=bot_id, task=task, prompt=prompt,
                                      retry_reason=retry_reason,
                                      verdicts=verdicts,
                                      final="HARD_CAP_REJECTED", served=False)
        raise LLMHardCappedError(f"{bot_id} hard cap {hard} reached")

    # Approved — serve and record
    pool_state.record_override(bot_id)
    text, prov, latency = await _serve(bot_id, task, prompt, preferred,
                                       temperature, max_tokens)
    pool_db.log_override_decision(bot_id=bot_id, task=task, prompt=prompt,
                                  retry_reason=retry_reason,
                                  verdicts=verdicts,
                                  final="APPROVED", served=True)
    pool_db.log_usage(bot_id=bot_id, task=task, provider=prov, key_idx=0,
                      prompt=prompt, latency_ms=latency,
                      input_tokens=None, output_tokens=None, success=True)
    return LLMResponse(text=text, provider=prov, bot_id=bot_id, task=task,
                       latency_ms=latency, override_used=True, verdicts=verdicts)


def call(bot_id: str, task: str, prompt: str, *,
         retry: bool = False, retry_reason: str | None = None,
         preferred_provider: str | None = None,
         temperature: float = 0.7, max_tokens: int = 1600) -> LLMResponse:
    """Synchronous entry point used by bots.

    Soft-cap check first. Under cap → serve directly. Over cap and not retry →
    LLMCappedError. Retry → run the 4-worker gate; APPROVED serves (if under
    hard cap), WORKER_REJECTED raises LLMWasteRejectedError.
    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    coro = acall(bot_id, task, prompt, retry=retry, retry_reason=retry_reason,
                 preferred_provider=preferred_provider,
                 temperature=temperature, max_tokens=max_tokens)
    if loop is None:
        return asyncio.run(coro)
    # We're inside an event loop — caller must await acall() instead.
    raise RuntimeError("inside event loop; use `await shared.llm.acall(...)` instead")


__all__ = ["call", "acall", "LLMResponse",
           "LLMCappedError", "LLMHardCappedError",
           "LLMWasteRejectedError", "LLMOverrideRateLimitedError",
           "LLMExhaustedError"]
