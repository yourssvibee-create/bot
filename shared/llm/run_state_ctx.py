"""Shared budget-gate run-state wiring.

Any bot that wants its LLM calls to escape worker 6's "no active run =
DENY" verdict must open a `bot_run_state` row around its job. This is
one import away:

    from shared.llm.run_state_ctx import job_run_state

    with job_run_state(bot_id="bot10", task="nightly",
                       expected_calls=350, expected_tokens=280_000) as hb:
        for item in items:
            process(item)
            hb()      # optional heartbeat every N items

bot10 shipped a copy of this as src/run_state.py (commit 8ec4f3b); this
module is the hoisted version so every other LLM bot uses the same
helper without duplicating ~60 lines of context-manager code.

Every pool_db call is best-effort — if Supabase is down, the job still
runs; worker 6 will just ABSTAIN until the DB comes back.
"""
from __future__ import annotations

import contextlib
from typing import Any, Callable, Iterator
from uuid import uuid4

from ..logging import get_logger

log = get_logger("llm.run_state_ctx")


@contextlib.contextmanager
def job_run_state(*, bot_id: str, task: str,
                  expected_calls: int | None = None,
                  expected_tokens: int | None = None,
                  run_id: str | None = None,
                  ) -> Iterator[Callable[[], None]]:
    """Context-manage a bot_run_state row around a job.

    Yields a zero-arg `hb()` callable the caller can invoke to heartbeat
    inside a long loop. The row is always cleared on exit, even when the
    body raises.
    """
    run_id = run_id or f"{bot_id}-{uuid4().hex[:8]}"

    # Lazy import — avoid dragging pool_db (and its transitive psycopg
    # import) into bots that only occasionally touch the gate.
    try:
        from . import pool_db
    except Exception as e:  # noqa: BLE001
        log.warning("run_state_ctx: pool_db import failed (%s); running without gate telemetry",
                    str(e)[:200])
        pool_db = None

    def hb() -> None:
        if pool_db is None:
            return
        try:
            pool_db.heartbeat_run_state(bot_id, run_id)
        except Exception as e:  # noqa: BLE001
            log.warning("heartbeat_run_state failed (%s): %s", bot_id, str(e)[:120])

    if pool_db is not None:
        try:
            pool_db.write_run_state(bot_id, run_id, task=task,
                                    expected_calls=expected_calls,
                                    expected_tokens=expected_tokens)
            log.info("run_state opened: %s (task=%s exp_calls=%s exp_tokens=%s)",
                     run_id, task, expected_calls, expected_tokens)
        except Exception as e:  # noqa: BLE001
            log.warning("write_run_state failed (%s): %s (non-fatal)",
                        bot_id, str(e)[:200])
    try:
        yield hb
    finally:
        if pool_db is not None:
            try:
                pool_db.clear_run_state(bot_id, run_id)
                log.info("run_state cleared: %s", run_id)
            except Exception as e:  # noqa: BLE001
                log.warning("clear_run_state failed (%s): %s", bot_id, str(e)[:200])


def mark_consumed(usage_id: int | None, *,
                  quality_score: float | None = None) -> None:
    """Thin wrapper around pool_db.mark_output_consumed.

    Accepts usage_id=None as a no-op so callers that receive an id from
    an upstream LLM helper (which may return None on best-effort DB
    failure) can call this unconditionally without an if-check.
    """
    if usage_id is None:
        return
    try:
        from . import pool_db
        pool_db.mark_output_consumed(usage_id, quality_score=quality_score)
    except Exception as e:  # noqa: BLE001
        log.warning("mark_consumed failed (usage_id=%s): %s", usage_id, str(e)[:200])


__all__ = ["job_run_state", "mark_consumed"]
