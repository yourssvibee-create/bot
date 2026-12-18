"""Supabase writes for llm_usage, llm_override_decisions, and the budget
gate state tables (bot_run_state, bot_budget_grants, bot_budget_rolling).

All writes are best-effort: DB failures are logged but never raise, so an
LLM call isn't blocked by telemetry being down. Callers that need to react
to a DB outage (e.g. the gate's fail-open path) should use `is_db_alive()`.
"""
from __future__ import annotations

import hashlib
from typing import Any, Optional

from ..logging import get_logger

log = get_logger("llm.pool_db")


def _prompt_hash(prompt: str) -> str:
    return hashlib.sha256(prompt.encode()).hexdigest()[:32]


# ---------------------------------------------------------------------------
# Health probe (used by failover)
# ---------------------------------------------------------------------------

def is_db_alive() -> bool:
    try:
        from .. import db
        db.fetch_one("SELECT 1 AS ok")
        return True
    except Exception as e:
        log.warning("pool_db_down", extra={"err": str(e)[:200]})
        return False


# ---------------------------------------------------------------------------
# llm_usage
# ---------------------------------------------------------------------------

def log_usage(*, bot_id: str, task: str, provider: str, key_idx: int,
              prompt: str, latency_ms: int, input_tokens: int | None,
              output_tokens: int | None, success: bool,
              error: str | None = None) -> int | None:
    """Insert one llm_usage row. Returns the new id (or None on failure)."""
    try:
        from .. import db
        row = db.fetch_one(
            """INSERT INTO llm_usage
               (bot_id, task, provider, key_idx, prompt_hash, latency_ms,
                input_tokens, output_tokens, success, error)
               VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
               RETURNING id""",
            (bot_id, task, provider, key_idx, _prompt_hash(prompt), latency_ms,
             input_tokens, output_tokens, success, (error or "")[:400] or None),
        )
        return int(row["id"]) if row else None
    except Exception as e:
        log.warning("llm_usage_db_write_failed", extra={"err": str(e)[:200]})
        return None


def mark_output_consumed(usage_id: int, *,
                         quality_score: float | None = None) -> None:
    """Mark an llm_usage row as consumed by a downstream processor.

    Called by bots AFTER they successfully use an LLM output (publish, send,
    render, etc.). Powers worker 4 (used_rate) and worker 7 (quality).
    """
    try:
        from .. import db
        db.execute(
            """UPDATE llm_usage
               SET output_consumed = true,
                   output_consumed_at = now(),
                   output_quality_score = COALESCE(%s, output_quality_score)
               WHERE id = %s""",
            (quality_score, usage_id),
        )
    except Exception as e:
        log.warning("mark_consumed_failed", extra={"err": str(e)[:200], "id": usage_id})


# ---------------------------------------------------------------------------
# llm_override_decisions (8-worker)
# ---------------------------------------------------------------------------

def log_override_decision(*, bot_id: str, task: str, prompt: str,
                          retry_reason: str | None,
                          verdicts: list[dict[str, Any]],
                          final: str, served: bool,
                          requested_tokens: int | None = None,
                          requested_calls: int | None = None,
                          measured_grant_tokens: int | None = None,
                          measured_grant_calls: int | None = None,
                          auto_approve_streak: bool = False) -> int | None:
    """Insert one llm_override_decisions row. Returns the new id.

    `verdicts` is a list of up to 8 dicts, each with keys: worker, verdict,
    reason, and optionally utility (worker 4). Order is positional
    (worker1..worker8).
    """
    try:
        from .. import db

        def v(i: int, key: str) -> Any:
            if i < len(verdicts):
                return verdicts[i].get(key)
            return None

        approve_count = sum(1 for w in verdicts
                            if (w or {}).get("verdict") == "APPROVE"
                            or (w or {}).get("passed") is True)

        row = db.fetch_one(
            """INSERT INTO llm_override_decisions
               (bot_id, task, prompt_hash, retry_reason,
                worker1_verdict, worker1_reason,
                worker2_verdict, worker2_reason,
                worker3_verdict, worker3_reason,
                worker4_verdict, worker4_reason, worker4_utility,
                worker5_verdict, worker5_reason,
                worker6_verdict, worker6_reason,
                worker7_verdict, worker7_reason,
                worker8_verdict, worker8_reason,
                debate_votes_approve,
                requested_tokens, requested_calls,
                measured_grant_tokens, measured_grant_calls,
                auto_approve_streak,
                final, served)
               VALUES (%s,%s,%s,%s,
                       %s,%s, %s,%s, %s,%s, %s,%s,%s,
                       %s,%s, %s,%s, %s,%s, %s,%s,
                       %s, %s,%s, %s,%s,
                       %s, %s,%s)
               RETURNING id""",
            (bot_id, task, _prompt_hash(prompt), retry_reason,
             v(0, "verdict"), v(0, "reason"),
             v(1, "verdict"), v(1, "reason"),
             v(2, "verdict"), v(2, "reason"),
             v(3, "verdict"), v(3, "reason"), v(3, "utility"),
             v(4, "verdict"), v(4, "reason"),
             v(5, "verdict"), v(5, "reason"),
             v(6, "verdict"), v(6, "reason"),
             v(7, "verdict"), v(7, "reason"),
             approve_count,
             requested_tokens, requested_calls,
             measured_grant_tokens, measured_grant_calls,
             auto_approve_streak,
             final, served),
        )
        return int(row["id"]) if row else None
    except Exception as e:
        log.warning("llm_override_db_write_failed", extra={"err": str(e)[:200]})
        return None


# ---------------------------------------------------------------------------
# bot_run_state (ephemeral)
# ---------------------------------------------------------------------------

def write_run_state(bot_id: str, run_id: str, task: str, *,
                    expected_calls: int | None = None,
                    expected_tokens: int | None = None) -> None:
    """Called at job start. Upserts the active run row for this bot."""
    try:
        from .. import db
        db.execute(
            """INSERT INTO bot_run_state
                 (bot_id, run_id, task, expected_calls, expected_tokens,
                  started_at, heartbeat_at, used_tokens, used_calls)
               VALUES (%s,%s,%s,%s,%s, now(), now(), 0, 0)
               ON CONFLICT (bot_id) DO UPDATE SET
                 run_id = EXCLUDED.run_id,
                 task = EXCLUDED.task,
                 expected_calls = EXCLUDED.expected_calls,
                 expected_tokens = EXCLUDED.expected_tokens,
                 started_at = now(),
                 heartbeat_at = now(),
                 used_tokens = 0,
                 used_calls = 0""",
            (bot_id, run_id, task, expected_calls, expected_tokens),
        )
    except Exception as e:
        log.warning("run_state_write_failed", extra={"err": str(e)[:200]})


def heartbeat_run_state(bot_id: str, run_id: str) -> None:
    try:
        from .. import db
        db.execute(
            """UPDATE bot_run_state SET heartbeat_at = now()
               WHERE bot_id = %s AND run_id = %s""",
            (bot_id, run_id),
        )
    except Exception as e:
        log.warning("run_state_heartbeat_failed", extra={"err": str(e)[:200]})


def clear_run_state(bot_id: str, run_id: str) -> None:
    try:
        from .. import db
        db.execute(
            "DELETE FROM bot_run_state WHERE bot_id = %s AND run_id = %s",
            (bot_id, run_id),
        )
    except Exception as e:
        log.warning("run_state_clear_failed", extra={"err": str(e)[:200]})


def read_run_state(bot_id: str) -> Optional[dict[str, Any]]:
    try:
        from .. import db
        return db.fetch_one(
            """SELECT bot_id, run_id, task, expected_calls, expected_tokens,
                      used_tokens, used_calls, started_at, heartbeat_at,
                      EXTRACT(EPOCH FROM (now() - heartbeat_at))::int AS hb_age_sec
               FROM bot_run_state WHERE bot_id = %s""",
            (bot_id,),
        )
    except Exception as e:
        log.warning("run_state_read_failed", extra={"err": str(e)[:200]})
        return None


def increment_run_state_usage(bot_id: str, *, tokens: int, calls: int) -> None:
    """Called by the router after a successful LLM call to keep
    bot_run_state.used_* in sync with reality."""
    try:
        from .. import db
        db.execute(
            """UPDATE bot_run_state
               SET used_tokens = used_tokens + %s,
                   used_calls = used_calls + %s,
                   heartbeat_at = now()
               WHERE bot_id = %s""",
            (tokens, calls, bot_id),
        )
    except Exception as e:
        log.warning("run_state_inc_failed", extra={"err": str(e)[:200]})


# ---------------------------------------------------------------------------
# bot_budget_grants
# ---------------------------------------------------------------------------

def write_grant(*, bot_id: str, task: str,
                grant_tokens: int, grant_calls: int,
                ttl_hours: int = 24,
                debate_id: int | None = None) -> int | None:
    try:
        from .. import db
        row = db.fetch_one(
            """INSERT INTO bot_budget_grants
                 (bot_id, task, grant_tokens, grant_calls, expires_at, debate_id)
               VALUES (%s,%s,%s,%s, now() + make_interval(hours => %s), %s)
               RETURNING id""",
            (bot_id, task, grant_tokens, grant_calls, ttl_hours, debate_id),
        )
        return int(row["id"]) if row else None
    except Exception as e:
        log.warning("grant_write_failed", extra={"err": str(e)[:200]})
        return None


def read_active_grant(bot_id: str, task: str) -> Optional[dict[str, Any]]:
    try:
        from .. import db
        return db.fetch_one(
            """SELECT id, grant_tokens, grant_calls,
                      consumed_tokens, consumed_calls, expires_at
               FROM bot_budget_grants
               WHERE bot_id = %s AND task = %s
                 AND expires_at > now()
               ORDER BY ts DESC LIMIT 1""",
            (bot_id, task),
        )
    except Exception as e:
        log.warning("grant_read_failed", extra={"err": str(e)[:200]})
        return None


def consume_grant(grant_id: int, *, tokens: int, calls: int) -> None:
    try:
        from .. import db
        db.execute(
            """UPDATE bot_budget_grants
               SET consumed_tokens = consumed_tokens + %s,
                   consumed_calls = consumed_calls + %s
               WHERE id = %s""",
            (tokens, calls, grant_id),
        )
    except Exception as e:
        log.warning("grant_consume_failed", extra={"err": str(e)[:200]})


# ---------------------------------------------------------------------------
# bot_budget_rolling (materialized view)
# ---------------------------------------------------------------------------

def read_bot_budget_rolling(bot_id: str) -> Optional[dict[str, Any]]:
    try:
        from .. import db
        return db.fetch_one(
            """SELECT bot_id, requests_1h, requests_24h, requests_7d,
                      approvals_24h, approvals_7d, denials_7d,
                      approval_rate_7d, last_denial_ts, refreshed_at,
                      EXTRACT(EPOCH FROM (now() - refreshed_at))::int AS staleness_sec
               FROM bot_budget_rolling WHERE bot_id = %s""",
            (bot_id,),
        )
    except Exception as e:
        log.warning("rolling_read_failed", extra={"err": str(e)[:200]})
        return None


def refresh_bot_budget_rolling() -> bool:
    try:
        from .. import db
        db.execute("REFRESH MATERIALIZED VIEW CONCURRENTLY bot_budget_rolling")
        return True
    except Exception as e:
        # First refresh needs non-concurrent; fall back.
        try:
            from .. import db
            db.execute("REFRESH MATERIALIZED VIEW bot_budget_rolling")
            return True
        except Exception as e2:
            log.warning("rolling_refresh_failed",
                        extra={"err": str(e2)[:200]})
            return False


def cleanup_stale_run_state(stale_hours: int = 2) -> int:
    """Delete bot_run_state rows whose heartbeat is older than `stale_hours`."""
    try:
        from .. import db
        row = db.fetch_one(
            """WITH d AS (
                 DELETE FROM bot_run_state
                 WHERE heartbeat_at < now() - make_interval(hours => %s)
                 RETURNING bot_id
               )
               SELECT COUNT(*) AS n FROM d""",
            (stale_hours,),
        )
        return int(row["n"]) if row else 0
    except Exception as e:
        log.warning("run_state_cleanup_failed", extra={"err": str(e)[:200]})
        return 0


# ---------------------------------------------------------------------------
# History worker query (approval rate + median grant last 7d)
# ---------------------------------------------------------------------------

def read_bot_history_7d(bot_id: str) -> dict[str, Any]:
    """Approval rate + median measured_grant_tokens across the last 7d."""
    try:
        from .. import db
        row = db.fetch_one(
            """WITH recent AS (
                 SELECT final, measured_grant_tokens, measured_grant_calls
                 FROM llm_override_decisions
                 WHERE bot_id = %s AND ts > now() - interval '7 days'
               )
               SELECT COUNT(*)                                                  AS total,
                      COUNT(*) FILTER (WHERE final = 'APPROVED')                AS approved,
                      percentile_cont(0.5) WITHIN GROUP (
                        ORDER BY measured_grant_tokens)
                        FILTER (WHERE final = 'APPROVED'
                                AND measured_grant_tokens IS NOT NULL)          AS median_tokens,
                      percentile_cont(0.5) WITHIN GROUP (
                        ORDER BY measured_grant_calls)
                        FILTER (WHERE final = 'APPROVED'
                                AND measured_grant_calls IS NOT NULL)           AS median_calls
               FROM recent""",
            (bot_id,),
        )
        if not row or (row.get("total") or 0) == 0:
            return {"total": 0, "approved": 0, "approval_rate": None,
                    "median_tokens": None, "median_calls": None}
        total = int(row["total"] or 0)
        approved = int(row["approved"] or 0)
        return {
            "total": total,
            "approved": approved,
            "approval_rate": approved / total if total else None,
            "median_tokens": int(row["median_tokens"]) if row.get("median_tokens") else None,
            "median_calls": int(row["median_calls"]) if row.get("median_calls") else None,
        }
    except Exception as e:
        log.warning("history_read_failed", extra={"err": str(e)[:200]})
        return {"total": 0, "approved": 0, "approval_rate": None,
                "median_tokens": None, "median_calls": None}


def count_consecutive_approvals_same_task(bot_id: str, task: str,
                                          window_days: int = 7) -> int:
    """Streak of consecutive APPROVED decisions for the same task."""
    try:
        from .. import db
        rows = db.fetch_all(
            """SELECT final FROM llm_override_decisions
               WHERE bot_id = %s AND task = %s
                 AND ts > now() - make_interval(days => %s)
               ORDER BY ts DESC LIMIT 50""",
            (bot_id, task, window_days),
        )
        streak = 0
        for r in rows:
            if r.get("final") == "APPROVED":
                streak += 1
            else:
                break
        return streak
    except Exception as e:
        log.warning("streak_read_failed", extra={"err": str(e)[:200]})
        return 0


def count_approvals_same_task_7d(bot_id: str, task: str) -> int:
    try:
        from .. import db
        row = db.fetch_one(
            """SELECT COUNT(*) AS n FROM llm_override_decisions
               WHERE bot_id = %s AND task = %s
                 AND final = 'APPROVED'
                 AND ts > now() - interval '7 days'""",
            (bot_id, task),
        )
        return int(row["n"]) if row else 0
    except Exception as e:
        log.warning("approval_count_failed", extra={"err": str(e)[:200]})
        return 0


# ---------------------------------------------------------------------------
# Output-quality signal (used by worker 4 + worker 7)
# ---------------------------------------------------------------------------

def read_output_signal(bot_id: str, *, n: int = 20) -> dict[str, Any]:
    """Return used_rate over last n rows and avg quality score over last 50."""
    try:
        from .. import db
        r_used = db.fetch_one(
            """SELECT COUNT(*) AS n,
                      COUNT(*) FILTER (WHERE output_consumed) AS used
               FROM (
                 SELECT output_consumed FROM llm_usage
                 WHERE bot_id = %s AND success = true
                 ORDER BY ts DESC LIMIT %s
               ) q""",
            (bot_id, n),
        )
        total = int((r_used or {}).get("n") or 0)
        used = int((r_used or {}).get("used") or 0)
        used_rate = (used / total) if total else None

        r_q = db.fetch_one(
            """SELECT AVG(output_quality_score)::float AS avg_q,
                      COUNT(*) AS n
               FROM (
                 SELECT output_quality_score FROM llm_usage
                 WHERE bot_id = %s AND output_quality_score IS NOT NULL
                 ORDER BY ts DESC LIMIT 50
               ) q""",
            (bot_id,),
        )
        avg_q = (r_q or {}).get("avg_q")
        return {"used_rate": used_rate, "sample": total,
                "avg_quality": float(avg_q) if avg_q is not None else None,
                "quality_sample": int((r_q or {}).get("n") or 0)}
    except Exception as e:
        log.warning("output_signal_failed", extra={"err": str(e)[:200]})
        return {"used_rate": None, "sample": 0,
                "avg_quality": None, "quality_sample": 0}


def count_recent_prompt_near_duplicates(bot_id: str, prompt_hash_prefix: str,
                                        window_hours: int = 24) -> int:
    """Count successful calls with matching prompt_hash in recent window.

    simhash lives in-memory (pool_state); this DB-side check is a fallback
    for worker 2 when the in-process cache is cold (fresh worker).
    """
    try:
        from .. import db
        row = db.fetch_one(
            """SELECT COUNT(*) AS n FROM llm_usage
               WHERE bot_id = %s AND success = true
                 AND prompt_hash = %s
                 AND ts > now() - make_interval(hours => %s)""",
            (bot_id, prompt_hash_prefix, window_hours),
        )
        return int(row["n"]) if row else 0
    except Exception as e:
        log.warning("dup_count_failed", extra={"err": str(e)[:200]})
        return 0
