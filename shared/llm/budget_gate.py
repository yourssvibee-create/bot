"""8-worker gate aggregator + measured-grant logic.

Call `run_gate(bot_id, task, prompt, retry_reason, requested_tokens,
requested_calls)` and get a `GateDecision` back. The caller (pool.acall)
is responsible for serving / denying based on `.final`.

Decision rules (per spec):
- hard veto: any worker returning verdict=DENY with hard_veto=True
  (today only Worker 2 "redundant spam" and Worker 8 "spam") → deny.
- approve_count (verdict=APPROVE) >= 6 → grant at measured need
- approve_count 4..5                   → grant with measured reduction
- approve_count < 4                    → deny
- 3+ ABSTAIN                           → deny ("insufficient signal")

Measured grant (tokens, same for calls):
- collect every worker's estimated_need_tokens
- median of those (not mean — resistant to outliers)
- fall back to requested * 0.75 if no estimates
- clamp to [0, min(requested, hard_cap - already_used_today)]
- auto_approve_streak (worker 8) overrides: 100% of requested
"""
from __future__ import annotations

import asyncio
import statistics
import time
from dataclasses import dataclass, field
from typing import Any

from ..logging import get_logger
from . import pool_db, workers

log = get_logger("llm.budget_gate")


# ---------------------------------------------------------------------------
# Verdict normalization
# ---------------------------------------------------------------------------

def _normalize(w: dict[str, Any]) -> dict[str, Any]:
    """Translate the legacy PASS/FAIL vocabulary (workers 1-4) into
    APPROVE/DENY so the aggregator can count uniformly."""
    v = (w or {}).get("verdict")
    if v in ("APPROVE", "DENY", "ABSTAIN"):
        return w
    if v == "PASS":
        w = {**w, "verdict": "APPROVE"}
    elif v == "FAIL":
        w = {**w, "verdict": "DENY"}
    elif v == "SKIPPED":
        w = {**w, "verdict": "ABSTAIN"}
    return w


# ---------------------------------------------------------------------------
# Decision object
# ---------------------------------------------------------------------------

@dataclass
class GateDecision:
    final: str                       # "APPROVED" | "WORKER_REJECTED" |
                                     # "INSUFFICIENT_SIGNAL" | "HARD_VETO" |
                                     # "SERVED_FROM_CACHE" | "FAIL_OPEN"
    verdicts: list[dict[str, Any]]
    approve_count: int = 0
    deny_count: int = 0
    abstain_count: int = 0
    hard_veto: bool = False
    grant_tokens: int = 0
    grant_calls: int = 0
    requested_tokens: int = 0
    requested_calls: int = 0
    auto_approve_streak: bool = False
    cached_response: str | None = None
    reason: str = ""
    debate_id: int | None = None

    @property
    def approved(self) -> bool:
        return self.final in ("APPROVED", "FAIL_OPEN", "SERVED_FROM_CACHE")


# ---------------------------------------------------------------------------
# Worker runner — ABSTAIN on any unhandled exception
# ---------------------------------------------------------------------------

_SAFE_WORKER = tuple[str, callable]


def _safe_run(fn, name: str, **kwargs) -> dict[str, Any]:
    try:
        return fn(**kwargs)
    except Exception as e:
        log.warning("worker_exception",
                    extra={"worker": name, "err": str(e)[:200]})
        return {"worker": name, "verdict": "ABSTAIN",
                "reason": f"exception: {str(e)[:120]}"}


async def _run_all(bot_id: str, task: str, prompt: str,
                   retry_reason: str,
                   requested_tokens: int | None) -> list[dict[str, Any]]:
    """Run all 8 workers in parallel via asyncio.to_thread (they are sync)."""
    kwargs = dict(bot_id=bot_id, task=task, prompt=prompt,
                  retry_reason=retry_reason,
                  requested_tokens=requested_tokens)
    specs = [
        (workers.spec_fit,       "spec_fit"),
        (workers.redundancy,     "redundancy"),
        (workers.pool_health,    "pool_health"),
        (workers.output_utility, "output_utility"),
        (workers.history,        "history"),
        (workers.work,           "work"),
        (workers.output,         "output"),
        (workers.frequency,      "frequency"),
    ]
    tasks = [asyncio.to_thread(_safe_run, fn, name, **kwargs) for fn, name in specs]
    return await asyncio.gather(*tasks)


def _run_all_sync(bot_id: str, task: str, prompt: str,
                  retry_reason: str,
                  requested_tokens: int | None) -> list[dict[str, Any]]:
    try:
        return asyncio.run(_run_all(bot_id, task, prompt, retry_reason, requested_tokens))
    except RuntimeError:
        loop = asyncio.new_event_loop()
        try:
            return loop.run_until_complete(
                _run_all(bot_id, task, prompt, retry_reason, requested_tokens))
        finally:
            loop.close()


# ---------------------------------------------------------------------------
# Measured grant
# ---------------------------------------------------------------------------

def _measured_grant(verdicts: list[dict[str, Any]], requested: int,
                    field_name: str, hard_cap_remaining: int | None) -> int:
    estimates = [v.get(field_name) for v in verdicts
                 if v.get(field_name) is not None and v.get(field_name) > 0]
    if estimates:
        grant = int(statistics.median(estimates))
    else:
        grant = int(requested * 0.75) if requested > 0 else 0
    grant = max(0, min(grant, requested))
    if hard_cap_remaining is not None:
        grant = min(grant, max(0, hard_cap_remaining))
    return grant


# ---------------------------------------------------------------------------
# Public entry
# ---------------------------------------------------------------------------

def run_gate(bot_id: str, task: str, prompt: str, *,
             retry_reason: str = "",
             requested_tokens: int = 0,
             requested_calls: int = 0,
             hard_cap_tokens_remaining: int | None = None,
             hard_cap_calls_remaining: int | None = None,
             verdicts_override: list[dict[str, Any]] | None = None
             ) -> GateDecision:
    """Run the 8-worker gate and compute the measured grant.

    `verdicts_override` is for tests — when provided, the workers aren't
    actually run and the aggregator just operates on the mocked verdicts.
    """
    t0 = time.perf_counter()
    raw = verdicts_override if verdicts_override is not None else \
        _run_all_sync(bot_id, task, prompt, retry_reason, requested_tokens)
    verdicts = [_normalize(v) for v in raw]

    approve = sum(1 for v in verdicts if v.get("verdict") == "APPROVE")
    deny    = sum(1 for v in verdicts if v.get("verdict") == "DENY")
    abstain = sum(1 for v in verdicts if v.get("verdict") == "ABSTAIN")

    # Hard-veto: any DENY whose reason contains 'spam' or 'runaway', or
    # whose worker explicitly flagged hard_veto=True.
    hard_veto = any(
        v.get("verdict") == "DENY" and (
            v.get("hard_veto") is True
            or any(k in (v.get("reason", "") or "").lower()
                   for k in ("spam", "runaway"))
        )
        for v in verdicts
    )

    # Auto-approve streak (worker 8).
    auto_streak = any(v.get("auto_approve") is True for v in verdicts)

    # Dedupe worker's cached response (worker 2).
    cached_response: str | None = None
    for v in verdicts:
        if v.get("worker") == "redundancy" and v.get("cached_response"):
            cached_response = v.get("cached_response")

    decision = GateDecision(
        final="UNSET",
        verdicts=verdicts,
        approve_count=approve, deny_count=deny, abstain_count=abstain,
        hard_veto=hard_veto,
        requested_tokens=requested_tokens,
        requested_calls=requested_calls,
        auto_approve_streak=auto_streak,
        cached_response=cached_response,
    )

    # ---- resolve ----
    if hard_veto:
        decision.final = "HARD_VETO"
        decision.reason = "hard-veto worker denied"
    elif cached_response is not None and approve < 6:
        # Dedupe says 'serve cached'; honour it.
        decision.final = "SERVED_FROM_CACHE"
        decision.reason = "near-duplicate prompt served from cache"
    elif approve >= 6:
        decision.final = "APPROVED"
        decision.reason = f"strong majority ({approve}/8)"
    elif abstain >= 3 and approve < 4:
        decision.final = "INSUFFICIENT_SIGNAL"
        decision.reason = f"{abstain} abstentions, not enough signal"
    elif 4 <= approve <= 5:
        decision.final = "APPROVED"
        decision.reason = f"simple majority ({approve}/8) with measured reduction"
    else:
        decision.final = "WORKER_REJECTED"
        decision.reason = f"minority approve ({approve}/8)"

    # ---- measured grant ----
    if decision.approved and decision.final != "SERVED_FROM_CACHE":
        if auto_streak:
            # Persistent-asking: 100% of requested, clamped by hard cap.
            g_tok = requested_tokens
            g_call = requested_calls
            if hard_cap_tokens_remaining is not None:
                g_tok = min(g_tok, max(0, hard_cap_tokens_remaining))
            if hard_cap_calls_remaining is not None:
                g_call = min(g_call, max(0, hard_cap_calls_remaining))
        else:
            g_tok = _measured_grant(verdicts, requested_tokens,
                                    "estimated_need_tokens", hard_cap_tokens_remaining)
            g_call = _measured_grant(verdicts, requested_calls,
                                     "estimated_need_calls", hard_cap_calls_remaining)
        decision.grant_tokens = g_tok
        decision.grant_calls = g_call

    log.info("gate_decision",
             extra={"bot_id": bot_id, "task": task, "final": decision.final,
                    "approve": approve, "deny": deny, "abstain": abstain,
                    "grant_tokens": decision.grant_tokens,
                    "grant_calls": decision.grant_calls,
                    "latency_ms": int((time.perf_counter() - t0) * 1000)})
    return decision


# ---------------------------------------------------------------------------
# Convenience: persist a decision + grant and return the debate_id
# ---------------------------------------------------------------------------

def persist_decision(decision: GateDecision, *, bot_id: str, task: str,
                     prompt: str, retry_reason: str | None) -> int | None:
    debate_id = pool_db.log_override_decision(
        bot_id=bot_id, task=task, prompt=prompt,
        retry_reason=retry_reason,
        verdicts=decision.verdicts,
        final=decision.final,
        served=decision.approved,
        requested_tokens=decision.requested_tokens,
        requested_calls=decision.requested_calls,
        measured_grant_tokens=decision.grant_tokens,
        measured_grant_calls=decision.grant_calls,
        auto_approve_streak=decision.auto_approve_streak,
    )
    decision.debate_id = debate_id
    if decision.final == "APPROVED" and decision.grant_tokens > 0:
        pool_db.write_grant(bot_id=bot_id, task=task,
                            grant_tokens=decision.grant_tokens,
                            grant_calls=decision.grant_calls,
                            debate_id=debate_id)
    return debate_id
