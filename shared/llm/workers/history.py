"""Worker 5 (history): approval-rate heuristic over the last 7 days.

- approval_rate > 0.7 → APPROVE with estimated_need = median(measured_grant_tokens)
- approval_rate < 0.2 → DENY (bot has been burning spend recently)
- otherwise → ABSTAIN
- no history at all → ABSTAIN
"""
from __future__ import annotations

from .. import pool_db


def check(bot_id: str, task: str, prompt: str,
          requested_tokens: int | None = None,
          **_kwargs) -> dict:
    stats = pool_db.read_bot_history_7d(bot_id)
    total = stats.get("total") or 0
    rate = stats.get("approval_rate")

    if total == 0 or rate is None:
        return {"worker": "history", "verdict": "ABSTAIN",
                "reason": "no 7d history",
                "estimated_need_tokens": None,
                "estimated_need_calls": None}

    if rate > 0.7:
        return {"worker": "history", "verdict": "APPROVE",
                "reason": f"7d approval rate {rate:.0%} ({stats['approved']}/{total})",
                "estimated_need_tokens": stats.get("median_tokens"),
                "estimated_need_calls": stats.get("median_calls")}

    if rate < 0.2:
        return {"worker": "history", "verdict": "DENY",
                "reason": f"7d approval rate {rate:.0%} ({stats['approved']}/{total})",
                "estimated_need_tokens": None,
                "estimated_need_calls": None}

    return {"worker": "history", "verdict": "ABSTAIN",
            "reason": f"7d approval rate {rate:.0%} inconclusive",
            "estimated_need_tokens": stats.get("median_tokens"),
            "estimated_need_calls": stats.get("median_calls")}
