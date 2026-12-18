"""bot10 run_state wiring: write_run_state on entry, clear on exit.

Monkeypatches shared.llm.pool_db so no real Supabase is touched. Verifies
the context manager:
- calls write_run_state with the right bot_id/task/expected_*
- yields a heartbeat callable
- calls clear_run_state even when the body raises
"""
from __future__ import annotations

from unittest.mock import patch

from src.run_state import job_run_state


def test_bot10_run_state_lifecycle_success():
    writes, clears, hbs = [], [], []

    with patch("shared.llm.pool_db.write_run_state",
               side_effect=lambda *a, **kw: writes.append((a, kw))), \
         patch("shared.llm.pool_db.clear_run_state",
               side_effect=lambda *a, **kw: clears.append((a, kw))), \
         patch("shared.llm.pool_db.heartbeat_run_state",
               side_effect=lambda *a, **kw: hbs.append((a, kw))):
        with job_run_state("nightly", expected_calls=350, expected_tokens=280_000) as hb:
            assert callable(hb)
            hb()
            hb()

    # one write on entry
    assert len(writes) == 1
    args, kwargs = writes[0]
    assert args[0] == "bot10"
    assert kwargs["task"] == "nightly"
    assert kwargs["expected_calls"] == 350
    assert kwargs["expected_tokens"] == 280_000

    # two heartbeats
    assert len(hbs) == 2

    # one clear on exit
    assert len(clears) == 1
    assert clears[0][0][0] == "bot10"


def test_bot10_run_state_cleared_even_on_exception():
    writes, clears = [], []
    with patch("shared.llm.pool_db.write_run_state",
               side_effect=lambda *a, **kw: writes.append(1)), \
         patch("shared.llm.pool_db.clear_run_state",
               side_effect=lambda *a, **kw: clears.append(1)):
        try:
            with job_run_state("nightly"):
                raise RuntimeError("boom")
        except RuntimeError:
            pass
    assert len(writes) == 1
    assert len(clears) == 1  # cleared even on exception


def test_bot10_run_state_tolerates_db_outage():
    """pool_db failures must NOT propagate — the job itself is more important."""
    def boom(*a, **kw):
        raise RuntimeError("supabase down")

    with patch("shared.llm.pool_db.write_run_state", side_effect=boom), \
         patch("shared.llm.pool_db.clear_run_state", side_effect=boom):
        with job_run_state("nightly"):
            pass  # must not raise
