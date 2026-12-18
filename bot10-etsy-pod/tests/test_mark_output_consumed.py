"""bot10 downstream mark_output_consumed wiring.

prompt_gen.plan_variants now returns the llm_usage.id of each Flux-prompt
generation call. orchestrator._process_one calls
shared.llm.pool_db.mark_output_consumed(uid) once a usable image is
produced, so the budget gate's output workers see which prompts were
used vs burned.
"""
from __future__ import annotations

from unittest.mock import patch

from src.design import prompt_gen


class _FakeOut:
    def __init__(self, text: str, usage_id: int | None):
        self.text = text
        self.usage_id = usage_id


def test_plan_variants_includes_usage_id():
    ids = iter([101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112])

    def fake_flux_prompt_with_id(**kw):
        return _FakeOut("a flux prompt", next(ids))

    with patch("src.design.prompt_gen.llm.flux_prompt_with_id",
               side_effect=fake_flux_prompt_with_id):
        plans = prompt_gen.plan_variants("coffee lover", ["morning routine"], per_angle=1)

    assert plans
    for p in plans:
        assert "usage_id" in p and isinstance(p["usage_id"], int)
        assert "flux_prompt" in p


def test_process_one_wires_mark_output_consumed():
    """Static check: _process_one in orchestrator.py imports and calls
    mark_output_consumed with plan['usage_id']. We can't import the whole
    orchestrator here because dedup.py requires the optional `simhash`
    package which isn't installed in test environments — do a focused
    text check instead to prove the wiring is present.
    """
    from pathlib import Path
    src_path = Path(__file__).resolve().parents[1] / "src" / "orchestrator.py"
    text = src_path.read_text(encoding="utf-8")
    assert "mark_output_consumed" in text, \
        "orchestrator._process_one should import mark_output_consumed"
    assert "plan.get(\"usage_id\")" in text, \
        "orchestrator._process_one should pull usage_id from the plan"
    # Call site must sit after flux_client.generate() so we only mark
    # prompts whose image actually generated.
    gen_idx = text.index("flux_client.generate")
    mark_idx = text.index("mark_output_consumed")
    assert mark_idx > gen_idx, \
        "mark_output_consumed must be called AFTER flux_client.generate"
