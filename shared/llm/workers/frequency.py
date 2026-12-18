"""Worker 8 (frequency): spam guard + persistent-asking auto-approve detection.

Reads bot_budget_rolling MV + recent llm_override_decisions. Rules:

- requests_1h > 10              → DENY (spam / runaway)
- 3+ consecutive APPROVED for same task in last 7d  → APPROVE + auto_approve_streak=true
- MV staleness > 30 min          → ABSTAIN + log warning
- otherwise                      → ABSTAIN
"""
from __future__ import annotations

from ...logging import get_logger
from .. import pool_db

log = get_logger("llm.worker.frequency")


def check(bot_id: str, task: str, prompt: str, **_kwargs) -> dict:
    rolling = pool_db.read_bot_budget_rolling(bot_id)

    # Staleness guard: MV refresh is on a 5-min cron; > 30 min means it's stuck.
    if rolling:
        stale = int(rolling.get("staleness_sec") or 0)
        if stale > 1800:
            log.warning("mv_stale", extra={"bot_id": bot_id, "stale_sec": stale})
            return {"worker": "frequency", "verdict": "ABSTAIN",
                    "reason": f"rolling MV stale ({stale}s)",
                    "auto_approve": False}

    requests_1h = int((rolling or {}).get("requests_1h") or 0)
    if requests_1h > 10:
        return {"worker": "frequency", "verdict": "DENY",
                "reason": f"spam: {requests_1h} override requests in last hour",
                "auto_approve": False,
                # Hard-veto signal for the aggregator:
                "hard_veto": True}

    # Persistent-asking detector.
    streak = pool_db.count_consecutive_approvals_same_task(bot_id, task, window_days=7)
    if streak >= 3:
        return {"worker": "frequency", "verdict": "APPROVE",
                "reason": f"persistent asking: {streak} consecutive approvals for '{task}'",
                "auto_approve": True}

    return {"worker": "frequency", "verdict": "ABSTAIN",
            "reason": f"no clear signal (1h={requests_1h}, streak={streak})",
            "auto_approve": False}
