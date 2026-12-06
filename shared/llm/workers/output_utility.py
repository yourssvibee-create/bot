"""Worker 4: how likely is this call's output to actually be used?

Only runs if workers 1-3 all pass (cheap guard). Queries the last 20 outputs
for this bot_id from llm_usage, computes used_rate, then makes ONE small
Groq llama-3.1-8b call to rate utility 0-100. Pass if >50.

If the small LLM call fails, we return a permissive PASS with utility=null so
the override can proceed — the whole point of Worker 4 is a sanity check,
not a hard gate on an unreachable API.
"""
from __future__ import annotations

import asyncio
import json

from ...logging import get_logger
from .spec_fit import _load_scope

log = get_logger("llm.worker.output_utility")


def _used_rate(bot_id: str) -> float:
    try:
        from ... import db
        rows = db.fetch_all(
            """SELECT success FROM llm_usage
               WHERE bot_id = %s
               ORDER BY ts DESC LIMIT 20""",
            (bot_id,),
        )
        if not rows:
            return 0.5  # unknown -> neutral
        ok = sum(1 for r in rows if r.get("success"))
        return ok / len(rows)
    except Exception as e:
        log.warning("output_utility_db_read_failed", extra={"err": str(e)[:200]})
        return 0.5


async def _rate_utility(bot_id: str, used_rate: float, retry_reason: str) -> tuple[int, str]:
    """Call Groq llama-3.1-8b for a utility score. Returns (utility, reasoning)."""
    try:
        from ..providers.groq import GroqProvider
        prov = GroqProvider()
        if not prov.enabled():
            return 60, "groq unavailable, permissive"
        scope = ", ".join(sorted(_load_scope(bot_id))) or "unknown"
        system = ("You rate whether an LLM call is likely to produce something useful. "
                  "Answer ONLY valid JSON: {\"utility\": 0-100, \"reasoning\": \"...\"}.")
        user = (f"Bot {bot_id} scope: {scope[:800]}. "
                f"Last 20 outputs had {used_rate*100:.0f}% success. "
                f"Retry reason: {retry_reason or '(none)'}. "
                f"Will this retry likely produce something used, or burned?")
        # override the score model to a small one
        prov.model_for = lambda role: "llama-3.1-8b-instant"  # type: ignore
        raw = await prov.draft(system, user, temperature=0.0, max_tokens=200)
        try:
            obj = json.loads(raw)
            u = int(obj.get("utility", 50))
            r = str(obj.get("reasoning", ""))[:200]
            return max(0, min(100, u)), r
        except Exception:
            return 60, "LLM returned non-JSON; permissive"
    except Exception as e:
        log.warning("output_utility_llm_failed", extra={"err": str(e)[:200]})
        return 60, f"LLM error; permissive ({str(e)[:80]})"


def check(bot_id: str, task: str, prompt: str, retry_reason: str = "", **_kwargs) -> dict:
    rate = _used_rate(bot_id)
    try:
        utility, reasoning = asyncio.run(_rate_utility(bot_id, rate, retry_reason))
    except RuntimeError:
        # We're already inside an event loop — run in a fresh one.
        loop = asyncio.new_event_loop()
        try:
            utility, reasoning = loop.run_until_complete(_rate_utility(bot_id, rate, retry_reason))
        finally:
            loop.close()
    passed = utility > 50
    return {"worker": "output_utility",
            "verdict": "PASS" if passed else "FAIL",
            "reason": f"utility={utility}; used_rate={rate*100:.0f}%; {reasoning}",
            "passed": passed, "utility": utility, "used_rate": rate}
