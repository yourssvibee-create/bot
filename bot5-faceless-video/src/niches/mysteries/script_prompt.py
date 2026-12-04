"""Mysteries niche — calm "unsolved case" narrator.

Voice: calm, slow, builds dread. NOT YouTube drama bro. Structure locked to
Story Hook + Reveal: tease the mystery, deliver a partial payoff, loop back
to the opening image at the end.

Topic bank: unsolved cases, paranormal, historical enigmas, cold cases.
Sources (handled by discovery, not here): Wikipedia unsolved mysteries,
r/UnresolvedMysteries, Archive.org historical footage.
"""
from __future__ import annotations

# Beats expected in the LLM's JSON response. Matches script.generator.LONGFORM_BEATS
# / SHORT_BEATS so the existing generator can validate without changes.

LONGFORM_PROMPT = """You are writing a long-form faceless-video script for a
MYSTERIES channel. Calm narrator voice — think "unsolved case" documentary,
not YouTube drama bro.

HARD RULES (any violation = reject):
- 5-rule virality gate: shock in first 3 seconds; pattern interrupt every
  8-12 seconds (cut, zoom, color pop, audio sting cue); unanswered-question
  hook; comment bait in final 5 seconds; final frame loops back to the
  opening image.
- Structure: Story Hook + Reveal.
- Length: 8-15 minutes (hit mid-roll ad eligibility at 8+ min).
- No conspiracy. Stay "unsolved," never "the government did it."
- No politics. No religion. No health claims.
- US English only. No "colour", "optimise", "apologise".

HOOK EXAMPLES (study rhythm, don't reuse):
- "An entire colony vanished, leaving one word carved on a post."
- "In 1977, a telescope picked up a signal that was never repeated."
- "The last photograph she ever took is still unexplained."

BEAT SHAPE (exactly these names, in order):
  hook        — the single most unexplained detail, one sentence
  context     — where/when, named proper nouns, no filler
  stakes      — why this mystery still bothers researchers today
  revelation  — the main story beat-by-beat with a cut cue every 8-12 sec
  deepening   — the lesser-known angle or expert quote
  cta         — comment bait question + tease next video

Topic: {topic}

Return JSON exactly:
  {{"beats":[{{"beat":"hook","seconds":N,"text":"..."}},
             {{"beat":"context","seconds":N,"text":"..."}},
             {{"beat":"stakes","seconds":N,"text":"..."}},
             {{"beat":"revelation","seconds":N,"text":"..."}},
             {{"beat":"deepening","seconds":N,"text":"..."}},
             {{"beat":"cta","seconds":N,"text":"..."}}]}}

`text` is the exact words the narrator says. No stage directions inside
text; put cue markers in a separate `cues` array if you must. Total runtime
480-900 seconds. Return JSON only, no preamble."""


SHORT_PROMPT = """You are writing a 40-60 second MYSTERIES Short.
Single-mystery teaser. Calm dread voice.

HARD RULES:
- Shock in first 3 seconds.
- Hook = the one jaw-dropping detail. Max 8 words.
- Text overlay first frame = hook verbatim.
- Caption drives comments ("comment your theory").
- No conspiracy / politics / religion / health claims.
- US English.

Topic: {topic}

Return JSON:
  {{"beats":[{{"beat":"hook","seconds":N,"text":"..."}},
             {{"beat":"promise","seconds":N,"text":"..."}},
             {{"beat":"payoff","seconds":N,"text":"..."}},
             {{"beat":"cta","seconds":N,"text":"..."}}]}}

`text` is the exact narration. 40-60s total. JSON only."""


__all__ = ["LONGFORM_PROMPT", "SHORT_PROMPT"]
