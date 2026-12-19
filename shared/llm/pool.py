"""Shared LLM pool orchestrator — top-level call() entry point.

Soft-cap (dual meter: tokens AND calls) / 8-worker-override-gate / hard-cap
enforcement around the existing router. Phase-4 bots migrate off the raw
`shared.llm.draft/score_json` to:

    from shared.llm import call as llm_call
    result = llm_call(bot_id="bot1", task="hook_gen", prompt="...",
                      requested_tokens=1600)

The function is sync for the convenience of bot code; it bridges to the
async router with asyncio.run(). If called from inside an event loop,
use pool.acall() instead.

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
from . import budget_gate, failover, key_pool, pool_db, pool_state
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
    """Raised when the budget gate rejects an override."""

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
    fail_open: bool = False
    verdicts: list[dict[str, Any]] = field(default_factory=list)
    grant_tokens: int = 0
    grant_calls: int = 0
    # llm_usage.id of the row written by log_usage() — downstream processors
    # pass this to pool_db.mark_output_consumed() once they confirm the
    # output was actually used. None when logging was best-effort and the
    # DB write failed, or when the response was served from cache.
    usage_id: int | None = None


# ---- cap helpers ----

def _env_int(*names: str, default: int) -> int:
    """Return the first env var whose value is a positive int, else default."""
    for n in names:
        v = os.environ.get(n)
        if v and v.strip().isdigit():
            return int(v.strip())
    return default


def _soft_cap(bot_id: str) -> int:
    # Persistent-asking escalation may bump soft cap in-process.
    override = failover.soft_cap_override(bot_id)
    if override is not None:
        return override
    u = bot_id.upper()
    return _env_int(f"{u}_LLM_CALLS_SOFT_CAP", f"{u}_LLM_SOFT_CAP", default=1500)


def _hard_cap(bot_id: str) -> int:
    u = bot_id.upper()
    return _env_int(f"{u}_LLM_CALLS_HARD_CAP", f"{u}_LLM_HARD_CAP", default=20000)


def _soft_cap_tokens(bot_id: str) -> int:
    u = bot_id.upper()
    v = _env_int(f"{u}_LLM_TOKENS_SOFT_CAP", f"{u}_LLM_SOFT_CAP_TOKENS", default=0)
    if v:
        return v
    # Default: soft_cap (calls) × 1600 tokens per call.
    return _soft_cap(bot_id) * 1600


def _hard_cap_tokens(bot_id: str) -> int:
    u = bot_id.upper()
    v = _env_int(f"{u}_LLM_TOKENS_HARD_CAP", f"{u}_LLM_HARD_CAP_TOKENS", default=0)
    if v:
        return v
    return _hard_cap(bot_id) * 1600


def _override_rate_limit(bot_id: str) -> int:
    v = os.environ.get(f"{bot_id.upper()}_LLM_OVERRIDE_RATE_LIMIT")
    return int(v) if v and v.isdigit() else 5


def _preferred_provider(bot_id: str) -> str | None:
    v = os.environ.get(f"{bot_id.upper()}_PREFERRED_PROVIDER", "").strip().lower()
    return v or None


# ---- provider selection ----

def _provider_pool(preferred: str | None) -> list[str]:
    # HuggingFace removed Dec 18 (all accounts out of free credits, HTTP 402 on
    # every call). Set HUGGINGFACE_CHAT_ENABLED=1 to put it back in rotation.
    default = ["gemini", "groq", "cloudflare", "openrouter", "cohere",
               "nvidia", "zai", "siliconflow"]
    default = [p for p in default if p in PROVIDER_REGISTRY]
    if preferred and preferred in PROVIDER_REGISTRY:
        return [preferred] + [p for p in default if p != preferred]
    return default


# ---- dual-meter helpers ----

def _both_caps_hit_soft(bot_id: str) -> tuple[bool, str]:
    """Return (True, reason) if EITHER the call cap or the token cap is hit."""
    calls = pool_state.today_calls(bot_id)
    tokens = pool_state.today_tokens(bot_id)
    sc = _soft_cap(bot_id)
    st = _soft_cap_tokens(bot_id)
    if calls >= sc:
        return True, f"calls {calls}/{sc}"
    if tokens >= st:
        return True, f"tokens {tokens}/{st}"
    return False, ""


def _hard_cap_remaining(bot_id: str) -> tuple[int, int]:
    """(tokens_remaining, calls_remaining) against hard cap today."""
    tok_rem = max(0, _hard_cap_tokens(bot_id) - pool_state.today_tokens(bot_id))
    call_rem = max(0, _hard_cap(bot_id) - pool_state.today_calls(bot_id))
    return tok_rem, call_rem


# ---- core serve ----

async def _serve(bot_id: str, task: str, prompt: str,
                 preferred: str | None, temperature: float,
                 max_tokens: int) -> tuple[str, str, int, int]:
    """Serve one LLM call. Returns (text, provider, latency_ms, est_tokens_used)."""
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
    pool_state.remember_prompt(bot_id, prompt, text)
    pool_state.increment_calls(bot_id)
    # Rough token accounting — providers don't always return usage;
    # use len(prompt)/4 + len(text)/4 as a cheap approximation.
    est_tokens = max(1, (len(prompt) + len(text)) // 4)
    pool_state.increment_tokens(bot_id, est_tokens)
    try:
        pool_db.increment_run_state_usage(bot_id, tokens=est_tokens, calls=1)
    except Exception:
        pass
    return text, prov, latency, est_tokens


# ---- failover-aware serve ----

async def _fail_open_serve(bot_id: str, task: str, prompt: str,
                           preferred: str | None, temperature: float,
                           max_tokens: int,
                           requested_tokens: int,
                           requested_calls: int,
                           retry_reason: str | None) -> LLMResponse:
    """DB is dead. Grant at requested×0.5, log locally, alert, serve."""
    grant_tokens = max(1, int(requested_tokens * 0.5)) if requested_tokens > 0 else max_tokens
    grant_calls = max(1, int(requested_calls * 0.5)) if requested_calls > 0 else 1
    failover.append_local_decision({
        "ts": time.time(), "bot_id": bot_id, "task": task,
        "retry_reason": retry_reason,
        "final": "FAIL_OPEN",
        "grant_tokens": grant_tokens, "grant_calls": grant_calls,
    })
    failover.alert("Supabase unavailable — fail-open 0.5× grant active",
                   bot_id=bot_id,
                   extra={"task": task, "grant_tokens": grant_tokens})
    text, prov, latency, _used = await _serve(bot_id, task, prompt, preferred,
                                              temperature, min(max_tokens, grant_tokens))
    return LLMResponse(text=text, provider=prov, bot_id=bot_id, task=task,
                       latency_ms=latency, override_used=True, fail_open=True,
                       grant_tokens=grant_tokens, grant_calls=grant_calls)


# ---- core call ----

async def acall(bot_id: str, task: str, prompt: str, *,
                retry: bool = False, retry_reason: str | None = None,
                preferred_provider: str | None = None,
                temperature: float = 0.7, max_tokens: int = 1600,
                requested_tokens: int | None = None,
                requested_calls: int | None = None) -> LLMResponse:
    """Async variant. See call() for semantics.

    `requested_tokens` and `requested_calls` are the ask on the retry path.
    If omitted on retry, we use max_tokens and 1 respectively.
    """
    preferred = (preferred_provider or _preferred_provider(bot_id))
    req_tok = requested_tokens if requested_tokens is not None else max_tokens
    req_call = requested_calls if requested_calls is not None else 1

    # ---- circuit breaker: gate is open → bypass with 0.5× ----
    if retry and failover.circuit_open(bot_id):
        g_tok = max(1, int(req_tok * 0.5))
        text, prov, latency, _used = await _serve(
            bot_id, task, prompt, preferred, temperature, min(max_tokens, g_tok))
        return LLMResponse(text=text, provider=prov, bot_id=bot_id, task=task,
                           latency_ms=latency, override_used=True, fail_open=True,
                           grant_tokens=g_tok, grant_calls=max(1, int(req_call * 0.5)))

    # ---- dual-meter soft-cap check ----
    hit_soft, soft_reason = _both_caps_hit_soft(bot_id)

    if not hit_soft and not retry:
        text, prov, latency, est = await _serve(bot_id, task, prompt, preferred,
                                                temperature, max_tokens)
        uid = pool_db.log_usage(bot_id=bot_id, task=task, provider=prov, key_idx=0,
                                prompt=prompt, latency_ms=latency,
                                input_tokens=len(prompt) // 4,
                                output_tokens=max(1, est - len(prompt) // 4),
                                success=True)
        return LLMResponse(text=text, provider=prov, bot_id=bot_id, task=task,
                           latency_ms=latency, usage_id=uid)

    if not retry:
        # Soft cap hit, no retry requested → deny.
        pool_db.log_usage(bot_id=bot_id, task=task, provider="none", key_idx=-1,
                          prompt=prompt, latency_ms=0,
                          input_tokens=None, output_tokens=None,
                          success=False, error=f"soft_cap_reached: {soft_reason}")
        raise LLMCappedError(
            f"{bot_id} soft cap reached ({soft_reason}); pass retry=True "
            "with retry_reason to invoke the 8-worker gate")

    # ---- retry path: override rate-limit check ----
    if pool_state.override_rate_last_hour(bot_id) >= _override_rate_limit(bot_id):
        raise LLMOverrideRateLimitedError(
            f"{bot_id} over hourly override rate ({_override_rate_limit(bot_id)}/hr)")

    # ---- DB alive check (fail-open if dead) ----
    if not pool_db.is_db_alive():
        return await _fail_open_serve(bot_id, task, prompt, preferred,
                                      temperature, max_tokens,
                                      req_tok, req_call, retry_reason)

    # ---- 8-worker gate ----
    tok_rem, call_rem = _hard_cap_remaining(bot_id)
    decision = budget_gate.run_gate(
        bot_id, task, prompt,
        retry_reason=retry_reason or "",
        requested_tokens=req_tok,
        requested_calls=req_call,
        hard_cap_tokens_remaining=tok_rem,
        hard_cap_calls_remaining=call_rem,
    )

    # ---- persist decision + grant ----
    budget_gate.persist_decision(decision, bot_id=bot_id, task=task,
                                 prompt=prompt, retry_reason=retry_reason)

    # Record override attempt for rate-limit tracking.
    pool_state.record_override(bot_id)

    # Update circuit-breaker state.
    failover.record_outcome(bot_id, approved=decision.approved)

    # ---- resolve the gate outcome ----
    if decision.final == "SERVED_FROM_CACHE":
        return LLMResponse(text=decision.cached_response or "",
                           provider="cache", bot_id=bot_id, task=task,
                           latency_ms=0, served_from_cache=True,
                           verdicts=decision.verdicts)

    if not decision.approved:
        reason_map = {
            "HARD_VETO": "hard-veto worker denied",
            "INSUFFICIENT_SIGNAL": "insufficient signal (3+ abstain)",
            "WORKER_REJECTED": decision.reason,
        }
        raise LLMWasteRejectedError(bot_id, reason_map.get(decision.final, decision.reason))

    # Approved — check hard cap before serving.
    if tok_rem <= 0 or call_rem <= 0:
        raise LLMHardCappedError(
            f"{bot_id} hard cap reached (tokens remaining={tok_rem}, calls={call_rem})")

    # ---- persistent-asking escalation: raise soft cap +20% at 10+ approvals ----
    approvals_same_task = pool_db.count_approvals_same_task_7d(bot_id, task)
    if approvals_same_task >= 10:
        failover.raise_soft_cap_20pct(bot_id, _soft_cap(bot_id))

    # Serve, clamped to the measured grant.
    serve_tokens = min(max_tokens, decision.grant_tokens) if decision.grant_tokens > 0 else max_tokens
    text, prov, latency, est = await _serve(bot_id, task, prompt, preferred,
                                            temperature, serve_tokens)

    # Consume the grant.
    if decision.debate_id:
        grant = pool_db.read_active_grant(bot_id, task)
        if grant:
            pool_db.consume_grant(int(grant["id"]), tokens=est, calls=1)

    uid = pool_db.log_usage(bot_id=bot_id, task=task, provider=prov, key_idx=0,
                            prompt=prompt, latency_ms=latency,
                            input_tokens=len(prompt) // 4,
                            output_tokens=max(1, est - len(prompt) // 4),
                            success=True)

    return LLMResponse(text=text, provider=prov, bot_id=bot_id, task=task,
                       latency_ms=latency, override_used=True,
                       verdicts=decision.verdicts,
                       grant_tokens=decision.grant_tokens,
                       grant_calls=decision.grant_calls,
                       usage_id=uid)


def call(bot_id: str, task: str, prompt: str, *,
         retry: bool = False, retry_reason: str | None = None,
         preferred_provider: str | None = None,
         temperature: float = 0.7, max_tokens: int = 1600,
         requested_tokens: int | None = None,
         requested_calls: int | None = None) -> LLMResponse:
    """Synchronous entry point used by bots.

    Dual-meter soft-cap check first (calls AND tokens). Under cap → serve.
    Over either cap and not retry → LLMCappedError. Retry → 8-worker gate;
    APPROVED serves a measured grant (if under hard cap), WORKER_REJECTED
    raises LLMWasteRejectedError.
    """
    try:
        loop = asyncio.get_running_loop()
    except RuntimeError:
        loop = None
    coro = acall(bot_id, task, prompt, retry=retry, retry_reason=retry_reason,
                 preferred_provider=preferred_provider,
                 temperature=temperature, max_tokens=max_tokens,
                 requested_tokens=requested_tokens,
                 requested_calls=requested_calls)
    if loop is None:
        return asyncio.run(coro)
    raise RuntimeError("inside event loop; use `await shared.llm.acall(...)` instead")


__all__ = ["call", "acall", "LLMResponse",
           "LLMCappedError", "LLMHardCappedError",
           "LLMWasteRejectedError", "LLMOverrideRateLimitedError",
           "LLMExhaustedError"]
