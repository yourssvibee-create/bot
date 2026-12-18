"""bot10 budget-gate run-state wiring.

Provides `job_run_state(task, expected_calls, expected_tokens)` as a
context manager that:
- writes a bot_run_state row at entry (uuid4-based run_id)
- heartbeats on __exit__ (short jobs) or via `hb()` for long loops
- clears the row at exit (both success + exception paths)

Worker 6 (work) in the budget gate reads this table to tell whether a
budget request comes from a real in-flight job or from code that
"just asked" — no run_state row means DENY.
"""
from __future__ import annotations

import contextlib
from uuid import uuid4

from shared.logging import get_logger

try:
    from shared.llm.pool_db import (
        clear_run_state,
        heartbeat_run_state,
        write_run_state,
    )
except Exception:  # noqa: BLE001 — pool_db unavailable shouldn't break the job
    write_run_state = None
    heartbeat_run_state = None
    clear_run_state = None

log = get_logger("bot10.run_state")

BOT_ID = "bot10"


@contextlib.contextmanager
def job_run_state(task: str, *,
                  expected_calls: int | None = None,
                  expected_tokens: int | None = None):
    """Context-manage a bot_run_state row around a job.

    Usage:
        with job_run_state("nightly", expected_calls=350, expected_tokens=280_000) as hb:
            for item in items:
                do_work(item)
                hb()  # optional, every N items
    """
    run_id = f"bot10-{uuid4().hex[:8]}"

    def hb() -> None:
        if heartbeat_run_state is None:
            return
        try:
            heartbeat_run_state(BOT_ID, run_id)
        except Exception as e:  # noqa: BLE001
            log.warning("heartbeat failed (non-fatal): %s", e)

    try:
        if write_run_state is not None:
            try:
                write_run_state(
                    BOT_ID, run_id, task=task,
                    expected_calls=expected_calls,
                    expected_tokens=expected_tokens,
                )
                log.info("run_state opened: %s (task=%s exp_calls=%s exp_tokens=%s)",
                         run_id, task, expected_calls, expected_tokens)
            except Exception as e:  # noqa: BLE001
                log.warning("run_state open failed (non-fatal): %s", e)
        yield hb
    finally:
        if clear_run_state is not None:
            try:
                clear_run_state(BOT_ID, run_id)
                log.info("run_state cleared: %s", run_id)
            except Exception as e:  # noqa: BLE001
                log.warning("run_state clear failed (non-fatal): %s", e)
