"""Supabase writes for llm_usage and llm_override_decisions.

Both are best-effort: DB failures are logged but never raise, so an LLM
call isn't blocked by telemetry being down.
"""
from __future__ import annotations

import hashlib
from typing import Any

from ..logging import get_logger

log = get_logger("llm.pool_db")


def _prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode()).hexdigest()[:32]


def log_usage(*, bot_id: str, task: str, provider: str, key_idx: int,
              prompt: str, latency_ms: int, input_tokens: int | None,
              output_tokens: int | None, success: bool, error: str | None = None) -> None:
    try:
        from .. import db
        db.execute(
            """INSERT INTO llm_usage
               (bot_id, task, provider, key_idx, prompt_hash, latency_ms,
                input_tokens, output_tokens, success, error)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
            (bot_id, task, provider, key_idx, _prompt_hash(prompt), latency_ms,
             input_tokens, output_tokens, success, (error or "")[:400] or None),
        )
    except Exception as e:
        log.warning("llm_usage_db_write_failed", extra={"err": str(e)[:200]})


def log_override_decision(*, bot_id: str, task: str, prompt: str,
                          retry_reason: str | None,
                          verdicts: list[dict[str, Any]],
                          final: str, served: bool) -> None:
    """verdicts is a list of 4 dicts, each with keys: worker, verdict, reason, utility?"""
    try:
        from .. import db
        def v(i: int, key: str) -> Any:
            if i < len(verdicts):
                return verdicts[i].get(key)
            return None
        db.execute(
            """INSERT INTO llm_override_decisions
               (bot_id, task, prompt_hash, retry_reason,
                worker1_verdict, worker1_reason,
                worker2_verdict, worker2_reason,
                worker3_verdict, worker3_reason,
                worker4_verdict, worker4_reason, worker4_utility,
                final, served)
               VALUES (%s,%s,%s,%s, %s,%s, %s,%s, %s,%s, %s,%s,%s, %s,%s)""",
            (bot_id, task, _prompt_hash(prompt), retry_reason,
             v(0, "verdict"), v(0, "reason"),
             v(1, "verdict"), v(1, "reason"),
             v(2, "verdict"), v(2, "reason"),
             v(3, "verdict"), v(3, "reason"), v(3, "utility"),
             final, served),
        )
    except Exception as e:
        log.warning("llm_override_db_write_failed", extra={"err": str(e)[:200]})
