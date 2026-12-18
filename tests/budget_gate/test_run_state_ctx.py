"""shared.llm.run_state_ctx.job_run_state lifecycle tests."""
from __future__ import annotations

from unittest.mock import patch

from shared.llm.run_state_ctx import job_run_state, mark_consumed


def test_job_run_state_writes_and_clears():
    writes, clears, hbs = [], [], []

    with patch("shared.llm.pool_db.write_run_state",
               side_effect=lambda *a, **kw: writes.append((a, kw))), \
         patch("shared.llm.pool_db.clear_run_state",
               side_effect=lambda *a, **kw: clears.append((a, kw))), \
         patch("shared.llm.pool_db.heartbeat_run_state",
               side_effect=lambda *a, **kw: hbs.append((a, kw))):
        with job_run_state(bot_id="bot_x", task="some_job",
                           expected_calls=500, expected_tokens=1_000_000) as hb:
            hb()
            hb()

    assert len(writes) == 1
    args, kwargs = writes[0]
    assert args[0] == "bot_x"
    assert kwargs["task"] == "some_job"
    assert kwargs["expected_calls"] == 500
    assert kwargs["expected_tokens"] == 1_000_000
    assert len(hbs) == 2
    assert len(clears) == 1


def test_job_run_state_clears_on_exception():
    clears = []
    with patch("shared.llm.pool_db.write_run_state"), \
         patch("shared.llm.pool_db.clear_run_state",
               side_effect=lambda *a, **kw: clears.append(1)):
        try:
            with job_run_state(bot_id="bot_x", task="boom"):
                raise RuntimeError("explode")
        except RuntimeError:
            pass
    assert len(clears) == 1


def test_job_run_state_tolerates_db_outage():
    def boom(*a, **kw):
        raise RuntimeError("supabase down")

    with patch("shared.llm.pool_db.write_run_state", side_effect=boom), \
         patch("shared.llm.pool_db.clear_run_state", side_effect=boom), \
         patch("shared.llm.pool_db.heartbeat_run_state", side_effect=boom):
        with job_run_state(bot_id="bot_x", task="t") as hb:
            hb()  # must not raise


def test_mark_consumed_noop_on_none():
    """Calling mark_consumed(None) is a legal no-op (callers don't have
    to guard against pool_db.log_usage having failed upstream)."""
    with patch("shared.llm.pool_db.mark_output_consumed") as marker:
        mark_consumed(None)
        mark_consumed(None, quality_score=85.0)
    marker.assert_not_called()


def test_mark_consumed_forwards_quality_score():
    with patch("shared.llm.pool_db.mark_output_consumed") as marker:
        mark_consumed(42, quality_score=73.5)
    marker.assert_called_once()
    _, kwargs = marker.call_args
    assert kwargs.get("quality_score") == 73.5
