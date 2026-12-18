"""The 8-worker budget gate.

Workers 1-4 are the original scope/dedupe/pool/output-utility gate; they
keep their legacy return shape ({verdict: PASS|FAIL, passed: bool, ...}).

Workers 5-8 are the budget-gate additions; they use the APPROVE/DENY/ABSTAIN
vocabulary + optional estimated_need_tokens/calls and auto_approve flags.

The aggregator in shared.llm.budget_gate normalizes the two shapes.
"""
from .spec_fit import check as spec_fit
from .redundancy import check as redundancy
from .pool_health import check as pool_health
from .output_utility import check as output_utility
from .history import check as history
from .work import check as work
from .output import check as output
from .frequency import check as frequency

__all__ = [
    "spec_fit", "redundancy", "pool_health", "output_utility",
    "history", "work", "output", "frequency",
]
