"""Worker 6 (work): is this bot actively running a declared job?

- no active run row → DENY  (budget asked without a job is suspicious)
- active run, expected_tokens known → APPROVE with estimated_need = remaining
- active run but expected_* is null → ABSTAIN

If bot_run_state is unavailable (table missing / DB down), return ABSTAIN
so one missing table never blocks a gate decision.
"""
from __future__ import annotations

from .. import pool_db


def check(bot_id: str, task: str, prompt: str, **_kwargs) -> dict:
    try:
        state = pool_db.read_run_state(bot_id)
    except Exception as e:
        return {"worker": "work", "verdict": "ABSTAIN",
                "reason": f"run_state unavailable: {str(e)[:120]}",
                "estimated_need_tokens": None,
                "estimated_need_calls": None}

    if not state:
        return {"worker": "work", "verdict": "DENY",
                "reason": "no active run (budget asked without a job)",
                "estimated_need_tokens": None,
                "estimated_need_calls": None}

    # Stale heartbeat (older than 15 min) is treated as no active run.
    hb_age = int(state.get("hb_age_sec") or 0)
    if hb_age > 900:
        return {"worker": "work", "verdict": "DENY",
                "reason": f"run heartbeat stale ({hb_age}s)",
                "estimated_need_tokens": None,
                "estimated_need_calls": None}

    exp_tok = state.get("expected_tokens")
    exp_calls = state.get("expected_calls")
    used_tok = int(state.get("used_tokens") or 0)
    used_calls = int(state.get("used_calls") or 0)

    if exp_tok is None and exp_calls is None:
        return {"worker": "work", "verdict": "ABSTAIN",
                "reason": f"active run '{state.get('run_id')}' but no expected budget",
                "estimated_need_tokens": None,
                "estimated_need_calls": None}

    remaining_tok = max(0, (exp_tok or 0) - used_tok) if exp_tok is not None else None
    remaining_calls = max(0, (exp_calls or 0) - used_calls) if exp_calls is not None else None

    return {"worker": "work", "verdict": "APPROVE",
            "reason": f"active run '{state.get('run_id')}' (used {used_tok}/{exp_tok} tok)",
            "estimated_need_tokens": remaining_tok,
            "estimated_need_calls": remaining_calls}
