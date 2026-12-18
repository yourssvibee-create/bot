"""bot10 run-state wrapper.

Thin per-bot shim around the hoisted shared helper so each bot's
orchestrator reads `from src.run_state import job_run_state` without
knowing the bot_id — it's baked in here.
"""
from __future__ import annotations

from shared.llm.run_state_ctx import (
    job_run_state as _shared_job_run_state,
    mark_consumed,
)

BOT_ID = "bot10"


def job_run_state(task: str, *,
                  expected_calls: int | None = None,
                  expected_tokens: int | None = None):
    return _shared_job_run_state(
        bot_id=BOT_ID, task=task,
        expected_calls=expected_calls, expected_tokens=expected_tokens,
    )


__all__ = ["job_run_state", "mark_consumed", "BOT_ID"]
