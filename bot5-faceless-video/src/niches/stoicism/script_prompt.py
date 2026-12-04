"""Stoicism niche — calm friend giving perspective, NOT a professor.

CRITICAL voice rule: feeling-first, never philosopher-first.
  ✅ "You are angry at something you cannot control."
  ❌ "Marcus Aurelius once said…"

Philosophy enters the script at ~10 seconds, after the feeling is named.
Corpus (public domain): Meditations, Letters from a Stoic, Discourses.
"""
from __future__ import annotations

LONGFORM_PROMPT = """You are writing a long-form faceless-video script for a
STOICISM channel. Voice: calm friend giving perspective, NOT a professor.

CRITICAL VOICE RULE — feeling-first, never philosopher-first:
  GOOD: "You are angry at something you cannot control."
  BAD : "Marcus Aurelius once said..."
The philosopher name does NOT appear until about 10 seconds in, AFTER the
feeling the viewer recognizes is already on screen.

HARD RULES (any violation = reject):
- 5-rule virality gate (shock in 3s / pattern interrupt every 8-12s /
  unanswered question / comment bait / loop back).
- Length: 8-15 min.
- No religion. (Philosophy only; Stoicism stays Stoicism.)
- No politics. No health claims.
- No motivational-guru cliches ("crush your goals", "level up", "grind").
- Title should be a declarative statement plus a modern pain word
  (anxiety / stress / procrastination / loneliness).
- US English.

HOOK EXAMPLES (study rhythm, don't reuse):
- "You are angry at something you cannot control."
- "The man who insulted you doesn't live in your head. You put him there."
- "Nothing happened to you today. You just reacted."

BEAT SHAPE (exactly these names, in order):
  hook        — the feeling the viewer recognizes. No philosopher name.
  context     — the modern scenario where this feeling shows up
  stakes      — what this costs the viewer if left alone
  revelation  — the Stoic insight (now the philosopher may be named)
  deepening   — one concrete practice the viewer can try today
  cta         — comment bait + next-video tease

Topic: {topic}

Return JSON exactly:
  {{"beats":[{{"beat":"hook","seconds":N,"text":"..."}},
             {{"beat":"context","seconds":N,"text":"..."}},
             {{"beat":"stakes","seconds":N,"text":"..."}},
             {{"beat":"revelation","seconds":N,"text":"..."}},
             {{"beat":"deepening","seconds":N,"text":"..."}},
             {{"beat":"cta","seconds":N,"text":"..."}}]}}

Total runtime 480-900 seconds. JSON only."""


SHORT_PROMPT = """You are writing a 20-60 second STOICISM Short.
Daily stoic quote dramatized OR single-concept teardown.

CRITICAL: feeling-first, never philosopher-first.
First frame = full-screen text; voice starts at 1 second.

HARD RULES:
- Hook = the feeling or the broken pattern. Max 10 words.
- No religion / politics / guru phrasing.
- US English.

Topic: {topic}

Return JSON:
  {{"beats":[{{"beat":"hook","seconds":N,"text":"..."}},
             {{"beat":"promise","seconds":N,"text":"..."}},
             {{"beat":"payoff","seconds":N,"text":"..."}},
             {{"beat":"cta","seconds":N,"text":"..."}}]}}

20-60s total. JSON only."""


__all__ = ["LONGFORM_PROMPT", "SHORT_PROMPT"]
