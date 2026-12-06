"""Worker 3: is the fleet healthy enough to approve a spend override?

FAIL if:
  - fleet_calls_today > 80% of daily ceiling, OR
  - >= 3 providers are in circuit-breaker state
"""
from __future__ import annotations

from .. import pool_state


def check(bot_id: str, task: str, prompt: str, **_kwargs) -> dict:
    ceiling = pool_state.fleet_daily_ceiling()
    used = pool_state.fleet_calls_today()
    tripped = pool_state.count_tripped_providers()
    frac = used / ceiling if ceiling else 0.0
    if frac > 0.8:
        return {"worker": "pool_health", "verdict": "FAIL",
                "reason": f"fleet at {frac:.0%} of {ceiling}/day",
                "passed": False, "fleet_used": used, "tripped": tripped}
    if tripped >= 3:
        return {"worker": "pool_health", "verdict": "FAIL",
                "reason": f"{tripped} providers tripped",
                "passed": False, "fleet_used": used, "tripped": tripped}
    return {"worker": "pool_health", "verdict": "PASS",
            "reason": f"fleet {frac:.0%}, {tripped} tripped",
            "passed": True, "fleet_used": used, "tripped": tripped}
