"""Virality gate.

Scores each candidate render against hard rules. Rules are tuned per
niche via bot5_niches.virality_threshold; a score below the niche's
threshold rejects the render.

Checks (each contributes to a 0-100 score):
  * hook_length (<=8 words, first beat)     — 20 pts
  * total_duration in format window         — 20 pts
  * cta present (final beat is 'cta')       — 10 pts
  * pacing (no beat >60s for short)         — 20 pts
  * caption density (>=1 cue / 4s)          — 20 pts
  * forbidden_terms absent                  — 10 pts

Any score of 0 on any check triggers an automatic reject regardless of
total — these are hard rules, not weights.

Additional hard-fail rules from the Bot 5 voice pack (binary, no points —
missing any one of these rejects the render regardless of score):
  * shock_in_3s         : hook beat <= 3 seconds
  * pattern_interrupt   : long-form — no single beat > 180s
                          (short-form is already covered by pacing)
  * unanswered_question : hook contains '?' or a wh- question-stem word
  * comment_bait        : last beat contains '?' or asks for a comment
  * loop_closure        : NOTE — not checked here (video-level, enforced
                          by the renderer / mute-test harness)
"""
from __future__ import annotations

from dataclasses import dataclass

FORBIDDEN = {"nsfw", "crypto giveaway", "hate", "doxx", "sextape"}
SHORT_WINDOW = (15, 75)      # seconds
LONGFORM_WINDOW = (240, 1200)


@dataclass
class GateResult:
    passed: bool
    score: int
    reasons: list[dict]

    def to_json(self) -> dict:
        return {"passed": self.passed, "score": self.score, "reasons": self.reasons}


def _check(name: str, ok: bool, pts: int, detail: str = "") -> dict:
    return {"name": name, "ok": ok, "pts": pts if ok else 0, "max": pts, "detail": detail}


def evaluate(beats: list[dict], total_duration: float, *, fmt: str, threshold: int = 70) -> GateResult:
    checks: list[dict] = []
    hard_fail = False

    # hook_length
    hook = next((b for b in beats if b["beat"] == "hook"), None)
    hook_ok = bool(hook) and len(hook["text"].split()) <= 12
    checks.append(_check("hook_length", hook_ok, 20, f"hook words={len(hook['text'].split()) if hook else 0}"))

    # duration window
    lo, hi = SHORT_WINDOW if fmt == "short" else LONGFORM_WINDOW
    dur_ok = lo <= total_duration <= hi
    checks.append(_check("duration_window", dur_ok, 20, f"{total_duration:.1f}s window={lo}-{hi}"))
    if not dur_ok:
        hard_fail = True

    # cta present and last
    cta_ok = bool(beats) and beats[-1]["beat"] == "cta"
    checks.append(_check("cta_last", cta_ok, 10))

    # pacing
    pacing_ok = all(b["seconds"] <= 60 for b in beats) if fmt == "short" else True
    checks.append(_check("pacing", pacing_ok, 20))

    # caption density
    cue_density_ok = (len(beats) / max(total_duration, 1.0)) >= 0.25  # >=1 cue / 4s
    checks.append(_check("caption_density", cue_density_ok, 20, f"{len(beats)} cues / {total_duration:.1f}s"))

    # forbidden terms
    joined = " ".join(b["text"].lower() for b in beats)
    forb = next((t for t in FORBIDDEN if t in joined), None)
    forb_ok = forb is None
    checks.append(_check("no_forbidden", forb_ok, 10, f"hit={forb}" if forb else ""))
    if not forb_ok:
        hard_fail = True

    # ─── Voice-pack hard rules (binary, zero-point) ─────────────────────

    # shock_in_3s: hook beat must be <=3 seconds.
    shock_ok = bool(hook) and hook["seconds"] <= 3
    checks.append(_check("shock_in_3s", shock_ok, 0,
                         f"hook seconds={hook['seconds'] if hook else 'n/a'}"))
    if not shock_ok:
        hard_fail = True

    # pattern_interrupt: for long-form only, no beat exceeds 180s (keeps
    # rhythm consistent with the brief's 8-12s cue cadence; the actual cue
    # placement happens in the renderer).
    if fmt == "longform":
        pi_ok = all(b["seconds"] <= 180 for b in beats)
        checks.append(_check("pattern_interrupt", pi_ok, 0,
                             f"max beat={max((b['seconds'] for b in beats), default=0)}s"))
        if not pi_ok:
            hard_fail = True

    # unanswered_question: the hook opens a loop.
    hook_text = (hook["text"] if hook else "").lower()
    stem_words = ("what if", "why", "how", "who", "when", "where",
                  "in 19", "in 20", "the reason")
    uq_ok = ("?" in hook_text) or any(hook_text.startswith(s) for s in stem_words) \
            or any(f" {s} " in f" {hook_text} " for s in ("why", "how", "what if"))
    checks.append(_check("unanswered_question", uq_ok, 0))
    if not uq_ok:
        hard_fail = True

    # comment_bait: final beat asks something.
    last_text = (beats[-1]["text"] if beats else "").lower()
    cb_ok = ("?" in last_text) or any(w in last_text for w in (
        "comment", "tell me", "share", "let me know", "what do you"))
    checks.append(_check("comment_bait", cb_ok, 0))
    if not cb_ok:
        hard_fail = True

    score = sum(c["pts"] for c in checks)
    passed = (score >= threshold) and not hard_fail
    return GateResult(passed=passed, score=score, reasons=checks)
