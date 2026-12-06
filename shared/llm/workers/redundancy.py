"""Worker 2: is this prompt a near-duplicate of a recent successful call?

Uses the in-memory simhash cache in pool_state. Hamming distance < 8 is a FAIL
(serve cached response when available). Pure in-memory, no LLM.
"""
from __future__ import annotations

from .. import pool_state


def check(bot_id: str, task: str, prompt: str, **_kwargs) -> dict:
    distance, cached = pool_state.find_near_duplicate(bot_id, prompt, max_distance=8)
    if distance < 8:
        return {"worker": "redundancy", "verdict": "FAIL",
                "reason": f"near-duplicate prompt (hamming={distance})",
                "passed": False, "cached_response": cached, "distance": distance}
    return {"worker": "redundancy", "verdict": "PASS",
            "reason": f"prompt is distinct (min hamming={distance})",
            "passed": True, "distance": distance}
