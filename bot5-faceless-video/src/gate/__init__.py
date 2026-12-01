"""Virality-rule gate (hard check).

A render that does not pass is never queued for upload.
"""
from .virality import evaluate, GateResult

__all__ = ["evaluate", "GateResult"]
