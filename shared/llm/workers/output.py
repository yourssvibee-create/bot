"""Worker 7 (output): deeper look at the last 50 outputs' quality.

Flow:
- avg_quality < 40 → DENY
- avg_quality > 70 → APPROVE
- otherwise → ONE cheap Groq llama-3.1-8b call that returns {utility: 0-100}
  * utility < 50 → DENY
  * utility >= 50 → APPROVE
- quality_sample == 0 and used_rate is unknown → ABSTAIN (no signal)
- Any error in the cheap LLM call → ABSTAIN (never block on LLM outage)
"""
from __future__ import annotations

import asyncio
import json

from ...logging import get_logger
from .. import pool_db
from .spec_fit import _load_scope

log = get_logger("llm.worker.output")


async def _rate_once(bot_id: str, used_rate: float | None, avg_q: float | None,
                     retry_reason: str) -> int | None:
    try:
        from ..providers.groq import GroqProvider
        prov = GroqProvider()
        if not prov.enabled():
            return None
        scope = ", ".join(sorted(_load_scope(bot_id))) or "unknown"
        system = ("You rate whether a budget-override LLM call is likely to produce "
                  "a usable output. Answer ONLY valid JSON: "
                  "{\"utility\": 0-100}. No prose, no backticks.")
        user = (f"Bot {bot_id} scope: {scope[:800]}. "
                f"Last 20 outputs' used_rate: {('%.0f%%' % (used_rate*100)) if used_rate is not None else 'unknown'}. "
                f"Avg quality score (last 50): {avg_q if avg_q is not None else 'unknown'}. "
                f"Retry reason: {retry_reason or '(none)'}. "
                f"Will this call likely produce something usable?")
        prov.model_for = lambda role: "llama-3.1-8b-instant"  # type: ignore
        raw = await prov.draft(system, user, temperature=0.0, max_tokens=80)
        obj = json.loads(raw)
        u = int(obj.get("utility", 50))
        return max(0, min(100, u))
    except Exception as e:
        log.warning("output_worker_llm_failed", extra={"err": str(e)[:200]})
        return None


def check(bot_id: str, task: str, prompt: str,
          retry_reason: str = "", **_kwargs) -> dict:
    sig = pool_db.read_output_signal(bot_id, n=20)
    avg_q = sig.get("avg_quality")
    used_rate = sig.get("used_rate")

    base = {"used_rate": used_rate, "avg_quality": avg_q}

    if avg_q is not None and avg_q < 40:
        return {"worker": "output", "verdict": "DENY",
                "reason": f"avg quality {avg_q:.1f} < 40 (last {sig.get('quality_sample')} rows)",
                **base}

    if avg_q is not None and avg_q > 70:
        return {"worker": "output", "verdict": "APPROVE",
                "reason": f"avg quality {avg_q:.1f} > 70",
                **base}

    # Mid-band OR no quality score yet — ask a cheap LLM.
    try:
        util = asyncio.run(_rate_once(bot_id, used_rate, avg_q, retry_reason))
    except RuntimeError:
        loop = asyncio.new_event_loop()
        try:
            util = loop.run_until_complete(_rate_once(bot_id, used_rate, avg_q, retry_reason))
        finally:
            loop.close()

    if util is None:
        return {"worker": "output", "verdict": "ABSTAIN",
                "reason": "mid-band quality, cheap LLM unavailable",
                **base}

    if util < 50:
        return {"worker": "output", "verdict": "DENY",
                "reason": f"cheap-LLM utility {util} < 50",
                "utility": util, **base}
    return {"worker": "output", "verdict": "APPROVE",
            "reason": f"cheap-LLM utility {util}",
            "utility": util, **base}
