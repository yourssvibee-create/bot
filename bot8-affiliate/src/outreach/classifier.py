"""Thin re-export of src.llm.classify_reply so callers can `from
src.outreach.classifier import classify`. Kept separate in case we
later want to layer a regex pre-filter + model confidence threshold."""
from __future__ import annotations

from src.llm import classify_reply as _classify

classify = _classify
__all__ = ["classify"]
