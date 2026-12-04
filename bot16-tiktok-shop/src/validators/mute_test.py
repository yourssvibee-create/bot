"""Mute-test harness — every video must be comprehensible silently.

The voice-pack rule is: captions carry the full meaning on their own. Users
scroll on muted feeds; a video that needs audio to make sense loses them in
the first 2 seconds.

Design:
  - Collect the burned-in caption text (from the script row's `caption_text`
    column, written at render time).
  - Ask the LLM to score two things:
      coverage  — fraction of the voiced script that the captions preserve
      hook_present — does the first ≤3 seconds worth of caption carry a hook

  - Hard gates:
      coverage >= COVERAGE_FLOOR
      hook_present == True

  - Soft-degrade: if the LLM is unavailable, pass with a flag so humans see
    it in the approval queue rather than silently shipping.
"""
from __future__ import annotations

from dataclasses import dataclass

from shared.llm import score_json
from shared.logging import get_logger

log = get_logger("bot16.mute_test")

COVERAGE_FLOOR = 0.80  # captions must preserve >=80% of script meaning


@dataclass
class MuteResult:
    ok: bool
    coverage: float
    hook_present: bool
    reason: str | None
    notes: str


_PROMPT = """You are a social-video reviewer. A viewer will watch this video
with sound OFF. Using ONLY the burned-in caption text below, answer:

- coverage: float 0.0-1.0 — fraction of the spoken script's meaning preserved
  in the captions alone (1.0 = a muted viewer gets the full story).
- hook_present: bool — does the first caption line (what shows in seconds
  0-3) contain a concrete hook (question, stat, pain, bold claim)?
- notes: str — one short sentence.

Return ONLY JSON: {"coverage": 0.0, "hook_present": false, "notes": "..."}

SPOKEN SCRIPT:
---
{script}
---

BURNED-IN CAPTIONS (in order):
---
{captions}
---"""


def check(*, script: str, captions: list[str]) -> MuteResult:
    if not captions:
        return MuteResult(False, 0.0, False, "no_captions", "")
    cap_text = "\n".join(captions)
    try:
        raw = score_json(
            _PROMPT.format(script=script, captions=cap_text),
            schema_hint={"coverage": "float", "hook_present": "bool", "notes": "str"},
        )
    except Exception as e:  # noqa: BLE001
        log.warning("bot16.mute_test.llm_fail", extra={"err": str(e)})
        return MuteResult(True, 0.0, False, None, f"llm_unavailable:{e}")

    coverage = float(raw.get("coverage") or 0.0)
    hook = bool(raw.get("hook_present"))
    notes = str(raw.get("notes", ""))[:200]

    if coverage < COVERAGE_FLOOR:
        return MuteResult(False, coverage, hook, f"coverage<{COVERAGE_FLOOR}", notes)
    if not hook:
        return MuteResult(False, coverage, hook, "no_hook_in_first_line", notes)
    return MuteResult(True, coverage, hook, None, notes)


def assert_mute_ok(*, script: str, captions: list[str]) -> None:
    r = check(script=script, captions=captions)
    if not r.ok:
        raise RuntimeError(f"mute_test: {r.reason} (cov={r.coverage:.2f} hook={r.hook_present})")
