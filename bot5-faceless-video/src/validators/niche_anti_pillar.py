"""Per-niche forbidden topics — gate before dispatch.

Shared bans (every niche):
  politics, religion (hard — Stoicism gets close and still stays
  philosophy), copyrighted characters, Ominvo brand mentions (12
  identities stay dark).

Per-niche bans:
  mysteries : conspiracy theories ("the government did it").
  stoicism  : religious / afterlife framing, motivational-guru cliches.
  wealth    : manifestation, get-rich-quick, crypto-giveaways, health
              claims ("cures anxiety"), guru cliches.

Returns findings; empty list = passes. Downstream decides drop vs ask.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable

from src.niches import NICHES, Niche


@dataclass(frozen=True)
class NicheFinding:
    rule: str
    detail: str
    span: str


# ─── Shared bans (every niche) ──────────────────────────────────────────

_POLITICS_RE = re.compile(
    r"\b(?:"
    r"Democrat|Republican|GOP|liberal\s+media|conservative\s+media"
    r"|Trump\s+(?:supporters?|voters?)|Biden\s+(?:supporters?|voters?)"
    r"|left[\s-]wing|right[\s-]wing|woke\s+agenda"
    r"|vote\s+(?:for|against)\s+\w+"
    r")\b",
    re.IGNORECASE,
)

_RELIGION_RE = re.compile(
    r"\b(?:"
    r"Jesus\s+(?:Christ|saves)|accept\s+Christ|born[\s-]again"
    r"|Allah\s+(?:is\s+)?great|the\s+Quran\s+says"
    r"|Buddha\s+taught|karma\s+will\s+get"
    r"|hell\s+is\s+real|heaven\s+awaits"
    r"|pray\s+to\s+God\s+for"
    r")\b",
    re.IGNORECASE,
)

_OMINVO_LEAK_RE = re.compile(r"\b(?:Ominvo|ominvo\.com|@omin_vo)\b", re.IGNORECASE)

_COPYRIGHT_CHARACTER_RE = re.compile(
    r"\b(?:"
    r"Mickey\s+Mouse|Pikachu|Pok[eé]mon|Mario|Spider[\s-]?Man|Batman"
    r"|Harry\s+Potter|Hogwarts|Darth\s+Vader|Baby\s+Yoda"
    r")\b",
    re.IGNORECASE,
)


# ─── Per-niche bans ─────────────────────────────────────────────────────

_CONSPIRACY_RE = re.compile(
    r"\b(?:"
    r"the\s+government\s+(?:covered|did|hid)\s+it"
    r"|deep\s+state|new\s+world\s+order"
    r"|false[\s-]flag|chemtrails?"
    r"|the\s+CIA\s+(?:killed|planted|hid)"
    r"|flat[\s-]earth"
    r")\b",
    re.IGNORECASE,
)

_AFTERLIFE_RE = re.compile(
    r"\b(?:"
    r"the\s+afterlife|soul\s+survives|past\s+lives"
    r"|reincarnation\s+is\s+real|spirit\s+guides"
    r")\b",
    re.IGNORECASE,
)

_GURU_CLICHE_RE = re.compile(
    r"\b(?:"
    r"crush\s+(?:your\s+)?goals|level\s+up\s+(?:your\s+)?life"
    r"|hustle\s+culture|grind\s+(?:never\s+stops|24/7)"
    r"|alpha\s+(?:male|mindset)|sigma\s+(?:male|mindset)"
    r"|high[\s-]value\s+man"
    r")\b",
    re.IGNORECASE,
)

_MANIFESTATION_RE = re.compile(
    r"\b(?:"
    r"law\s+of\s+attraction"
    r"|manifest(?:ing)?\s+(?:wealth|money|abundance)"
    r"|the\s+universe\s+(?:will\s+)?provides?"
    r"|vibration(?:al)?\s+frequency"
    r"|abundance\s+mindset\s+attracts"
    r")\b",
    re.IGNORECASE,
)

_GET_RICH_QUICK_RE = re.compile(
    r"\b(?:"
    r"get\s+rich\s+quick"
    r"|\$\d+(?:k|,000)\s+in\s+(?:24|48|72)\s+hours?"
    r"|double\s+your\s+money\s+(?:in\s+)?(?:a\s+)?week"
    r"|crypto\s+giveaway|free\s+Bitcoin"
    r"|guaranteed\s+(?:returns?|profits?)"
    r")\b",
    re.IGNORECASE,
)

_HEALTH_CLAIM_RE = re.compile(
    r"\b(?:"
    r"cures?\s+(?:your\s+)?(?:anxiety|depression|chronic\s+pain|cancer|diabetes)"
    r"|treats?\s+(?:anxiety|depression|chronic\s+pain)"
    r"|FDA[\s-]approved"
    r"|clinically\s+proven\s+to\s+(?:cure|treat)"
    r")\b",
    re.IGNORECASE,
)


# ─── Runners ────────────────────────────────────────────────────────────

def _finding(rule: str, m: re.Match, detail: str) -> NicheFinding:
    return NicheFinding(rule=rule, detail=detail, span=m.group(0)[:80])


def _run(regex: re.Pattern, text: str, rule: str, detail: str) -> list[NicheFinding]:
    m = regex.search(text)
    return [_finding(rule, m, detail)] if m else []


def check(text: str, niche: Niche) -> list[NicheFinding]:
    if niche not in NICHES:
        raise ValueError(f"unknown niche: {niche}")
    out: list[NicheFinding] = []
    # Shared
    out += _run(_POLITICS_RE, text, "politics", "political framing kills reach")
    out += _run(_RELIGION_RE, text, "religion", "religious framing banned across all niches")
    out += _run(_OMINVO_LEAK_RE, text, "ominvo_leak", "no Ominvo mention on brand-separated channels")
    out += _run(_COPYRIGHT_CHARACTER_RE, text, "copyright_character", "likely IP violation")
    # Per-niche
    if niche == "mysteries":
        out += _run(_CONSPIRACY_RE, text, "conspiracy", "stay 'unsolved', never 'the government did it'")
    elif niche == "stoicism":
        out += _run(_AFTERLIFE_RE, text, "afterlife", "Stoicism stays philosophy, not metaphysics")
        out += _run(_GURU_CLICHE_RE, text, "guru_cliche", "motivational-guru phrasing")
    elif niche == "wealth":
        out += _run(_MANIFESTATION_RE, text, "manifestation", "Wealth stays math, never manifestation")
        out += _run(_GET_RICH_QUICK_RE, text, "get_rich_quick", "no get-rich-quick framing")
        out += _run(_HEALTH_CLAIM_RE, text, "health_claim", "no 'cures anxiety' / medical claims")
        out += _run(_GURU_CLICHE_RE, text, "guru_cliche", "no hustle / sigma / alpha cliches")
    return out


def passes(text: str, niche: Niche) -> bool:
    return not check(text, niche)


def summarize(findings: Iterable[NicheFinding]) -> str:
    items = list(findings)
    if not items:
        return "OK"
    return "; ".join(f"{f.rule}:{f.span}" for f in items)


__all__ = ["NicheFinding", "check", "passes", "summarize"]
