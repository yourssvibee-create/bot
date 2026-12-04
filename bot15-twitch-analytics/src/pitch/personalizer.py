"""One-observation-or-SKIP personalization for Bot 19.

Returns a concrete observation string drawn from the streamer's own channel
data. Rejects flattery and generic templates.
"""
from __future__ import annotations

import re

from shared.logging import get_logger

from src import llm
from src.report import pdf_generator

log = get_logger("bot15.pitch.personalizer")

_FLATTERY = (
    "love your content", "big fan", "huge fan", "killing it", "amazing channel",
)


def _confidence(obs: str) -> float:
    low = obs.lower()
    if any(b in low for b in _FLATTERY):
        return 0.0
    has_number = bool(re.search(r"\d", obs))
    has_metric_term = bool(re.search(
        r"(chat|clip|raid|sub|view|follower|category|velocity|duration|schedule)", low
    ))
    return 0.6 + (0.2 if has_number else 0) + (0.2 if has_metric_term else 0)


def one_observation(streamer: dict) -> str | None:
    f = pdf_generator.recent_finding(str(streamer["id"]))
    if f is None:
        return None
    seed = (
        f"Metric: {f.label} = {f.metric_value} vs category median {f.benchmark}. "
        "Write ONE sentence (<=35 words) that a data analyst would say to the streamer "
        "pointing out this concrete observation. No flattery. No generic praise."
    )
    out = llm.draft(seed).text.strip()
    conf = _confidence(out)
    if conf < 0.9 or len(out) < 20:
        log.info("skip_low_conf", extra={"handle": streamer.get("handle"), "conf": conf})
        return None
    return out


__all__ = ["one_observation"]
