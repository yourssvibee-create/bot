"""Wealth niche — direct, no-BS, stat-forward. Rich-mentor-who-doesn't-coddle.

Structure locked: Shock-stat hook + transformation reveal.
Sources (handled by discovery): r/personalfinance trending threads,
r/financialindependence case studies, compound-interest math, verified
self-made founder stories.
"""
from __future__ import annotations

LONGFORM_PROMPT = """You are writing a long-form faceless-video script for a
WEALTH channel. Voice: direct, no-BS, stat-forward — the mentor who
respects the viewer enough to not coddle them.

HARD RULES (any violation = reject):
- 5-rule virality gate.
- Open with a SPECIFIC NUMBER tied to a concrete outcome. No generic
  "building wealth" opener.
- Length: 8-15 min.
- Title = specific number + outcome. GOOD: "Save $5/day = $1.2M by 65".
  BAD: "How to build wealth".
- No manifestation. No get-rich-quick. No crypto-giveaway nonsense.
- No politics. No health claims. No religion.
- No motivational-guru cliches. No "hustle" language.
- US English.

HOOK EXAMPLES (study rhythm, don't reuse):
- "This 2-minute rule ends procrastination."
- "Nobody is coming to save you. Here's why that's good news."
- "If you save $5 a day starting at 25, you retire with $1.2M. Here's why almost nobody does it."

BEAT SHAPE (exactly these names, in order):
  hook        — the shock stat, one sentence, specific number
  context     — who this stat applies to, why it holds up
  stakes      — what the viewer loses by ignoring it
  revelation  — the mindset or math trick that unlocks it
  deepening   — one verified real example (name a source)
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


SHORT_PROMPT = """You are writing a 20-45 second WEALTH Short.
Money hack / stat shocker / mindset flip.

HARD RULES:
- First 2 seconds = the hook (shock stat preferred).
- No manifestation / crypto giveaways / health claims.
- No "hustle" / "crush it" / guru cliches.
- US English.

Topic: {topic}

Return JSON:
  {{"beats":[{{"beat":"hook","seconds":N,"text":"..."}},
             {{"beat":"promise","seconds":N,"text":"..."}},
             {{"beat":"payoff","seconds":N,"text":"..."}},
             {{"beat":"cta","seconds":N,"text":"..."}}]}}

20-45s total. JSON only."""


__all__ = ["LONGFORM_PROMPT", "SHORT_PROMPT"]
