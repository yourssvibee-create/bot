"""Signal 3 — keyword-hit scorer.

Per-brand hype-word lists. Transcript snippet comes in, score 0..1 goes
out. Scoring = (unique_hit_categories / 3) clamped at 1, with a floor of
0.25 when any single strong-trigger word fires (profanity, screaming
indicators). Case-insensitive, word-boundary matched.

These lists are the bootstrapping priors; nightly a review loop can
re-tune them from posts whose views / ratio diverges from llm_virality.
Not in this session.
"""
from __future__ import annotations

import re
from typing import Dict, List, Tuple

# ─── Brand hype lexicons ────────────────────────────────────────────────
# Keep categories small (3-5 words each) so a 20-second snippet can
# plausibly hit multiple without being padded.

_VIRAL_CLIPS = {
    "shock":    [r"no way", r"holy shit", r"unbelievable", r"are you serious",
                 r"wait what", r"you're kidding"],
    "emotion":  [r"i cried", r"breaks my heart", r"terrified", r"traumatiz(ed|ing)",
                 r"deepest", r"never told anyone"],
    "insight":  [r"nobody talks about", r"the real reason", r"the truth is",
                 r"here's why", r"people don't realize"],
    "strong":   [r"\bfuck\b", r"\bshit\b", r"screaming", r"\bbanged?\b"],
}

_GTA6 = {
    "leak":     [r"leaked?", r"insider", r"datamined?", r"confirmed",
                 r"first look", r"exclusive"],
    "hype":     [r"map size", r"vice city", r"launch date", r"release window",
                 r"rockstar said", r"trailer"],
    "signal":   [r"gta ?6", r"grand theft auto", r"\bgta\b", r"vi"],
    "strong":   [r"\bdelay(ed)?\b", r"cancelled", r"beta leak"],
}

_CONTROVERSIES = {
    "beef":     [r"responded to", r"clap(ped|back)", r"exposed?", r"beef with",
                 r"called out", r"shots fired"],
    "drama":    [r"apologiz(ed|e|ing)", r"cancelled", r"ban(ned|ning)?",
                 r"livestream", r"on stream", r"caught"],
    "signal":   [r"hasan", r"kai cenat", r"xqc", r"adin", r"ishowspeed",
                 r"keemstar", r"dr ?disrespect"],
    "strong":   [r"\bfuck you\b", r"snitch", r"racist", r"receipts"],
}

_LEXICONS: Dict[str, Dict[str, List[str]]] = {
    "viral_clips":    _VIRAL_CLIPS,
    "gta6vault":      _GTA6,
    "controversies":  _CONTROVERSIES,
}

# Pre-compile to one regex per category (alternation), lazy once.
_COMPILED: Dict[str, Dict[str, re.Pattern]] = {}


def _compiled_for(brand: str) -> Dict[str, re.Pattern]:
    if brand in _COMPILED:
        return _COMPILED[brand]
    lex = _LEXICONS.get(brand)
    if not lex:
        return {}
    out = {
        cat: re.compile(r"(?i)\b(?:" + "|".join(words) + r")\b")
        for cat, words in lex.items()
    }
    _COMPILED[brand] = out
    return out


def score(text: str, brand: str) -> Tuple[float, List[str]]:
    """Return (score 0..1, list of categories hit). Empty text -> 0."""
    if not text or not text.strip():
        return 0.0, []
    compiled = _compiled_for(brand)
    if not compiled:
        return 0.0, []

    hit_cats: list[str] = []
    strong_fired = False
    for cat, pat in compiled.items():
        if pat.search(text):
            hit_cats.append(cat)
            if cat == "strong":
                strong_fired = True

    non_strong = [c for c in hit_cats if c != "strong"]
    base = min(len(non_strong) / 3.0, 1.0)
    if strong_fired:
        base = max(base, 0.25)
    return round(base, 3), hit_cats
