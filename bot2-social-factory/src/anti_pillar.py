"""Anti-pillar gate — rejects a draft before it reaches dispatch / approval.

Rules (from the Bot 2 voice pack):

  1. "We" not "I" — Ominvo is a team speaking. Any top-level "I " or "my "
     statement that frames Ominvo as a solo-founder is a fail. "I think"
     inside a quoted customer line is fine; "I built this" is not.
  2. US English only. "apologise", "colour", "optimise", "realise",
     "recognise", "organisation" are fails. The site has this bug; our
     posts fix it.
  3. No banned claims. Never say Meta / Facebook reviews / Instagram
     reviews / Trustpilot / Yelp are supported — those are coming soon,
     not shipped.
  4. No hype openings — "🚀 Just launched", "Big news:", "Excited to
     announce".
  5. No fake vulnerability — "Nobody wanted to hire me so I built this",
     "I almost gave up".
  6. No AI listicle phrasing — "10 ways to…", "Top 7 tips for…",
     "Here are 5 reasons".
  7. No 3+ emoji stuffing.
  8. On X / Bluesky / Threads, no "what do you think?" sign-off.
  9. Credibility (Quora only): must name a non-Ominvo tool alongside
     Ominvo. Shared with Bot 1; sourced from the same alternatives list.

The gate returns a list of failures. An empty list means "pass".
Downstream decides whether to drop the draft or ask for a regenerate.
"""
from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Iterable, Literal

Mode = Literal["omin_vo", "shop", "affiliate"]

# Mirror Bot 1's alternatives list so Quora credibility stays in sync.
NON_OMINVO_ALTERNATIVES: tuple[str, ...] = (
    "Birdeye", "Podium", "Grade.us", "ReviewTrackers",
    "NiceJob", "Swell", "Trustmary",
)


@dataclass(frozen=True)
class AntiPillarFinding:
    rule: str            # short slug, e.g. "we_not_i"
    detail: str          # human-readable match
    span: str            # the matched phrase (first 80 chars)


# ─── Rule inventory ──────────────────────────────────────────────────────

# Solo-founder phrasings. Deliberately narrow — "I think" / "I agree" don't
# fail this check; only self-attribution of Ominvo does.
_SOLO_FOUNDER_RE = re.compile(
    r"\b(?:"
    r"I\s+(?:built|made|run|launched|created|founded|started|designed)\s+(?:Ominvo|this\s+(?:tool|product|platform|SaaS|app))"
    r"|my\s+(?:customers?|users?|tool|product|platform|SaaS|app|business)"
    r"|I'?m\s+the\s+(?:founder|creator|maker|solo\s+founder)\s+of\s+Ominvo"
    r"|as\s+a\s+solo\s+founder"
    r")\b",
    re.IGNORECASE,
)

# British spellings used in the brief's flag.
_BRITISH_WORDS = (
    "apologise", "apologised", "apologising",
    "colour", "colours", "coloured",
    "optimise", "optimised", "optimising",
    "realise", "realised", "realising",
    "recognise", "recognised", "recognising",
    "organisation", "organisations",
    "behaviour", "behaviours",
    "favour", "favours", "favoured",
    "licence",  # noun; "license" is the US form both ways
    "centre", "centres",
)

# Banned product claims — mirror of Bot 1's list, trimmed to Bot 2's context.
_BANNED_CLAIM_RE = re.compile(
    r"\b(?:"
    r"Ominvo\s+supports\s+(?:Meta|Facebook\s+reviews|Instagram\s+reviews|Trustpilot|Yelp)"
    r"|we\s+(?:integrate|support|pull|handle|cover)\s+(?:with\s+)?(?:Meta|Facebook\s+reviews|Instagram\s+reviews|Trustpilot|Yelp)"
    r"|works?\s+with\s+(?:Meta|Trustpilot|Yelp)\s+reviews?"
    r"|(?:Meta|Facebook|Instagram|Trustpilot|Yelp)\s+reviews?\s+(?:are\s+)?(?:now\s+)?(?:live|supported|available)"
    r")\b",
    re.IGNORECASE,
)

_HYPE_OPENING_RE = re.compile(
    r"^\s*(?:🚀|⚡|🔥|✨)|"
    r"^\s*(?:Just\s+launched|Big\s+news[:!]|Excited\s+to\s+announce|Thrilled\s+to\s+announce|BREAKING[:!])",
    re.IGNORECASE,
)

_FAKE_VULNERABILITY_RE = re.compile(
    r"\b(?:"
    r"nobody\s+(?:wanted\s+to\s+hire|would\s+hire)\s+me"
    r"|I\s+almost\s+gave\s+up"
    r"|I\s+was\s+broke\s+and\s+(?:built|made)"
    r"|I\s+had\s+nothing\s+left"
    r"|got\s+fired[,\s]+(?:so|and)\s+(?:I\s+)?built"
    r")\b",
    re.IGNORECASE,
)

_LISTICLE_RE = re.compile(
    r"(?:"
    r"\b(?:top|here\s+are|the)\s+(?:\d+|three|five|seven|ten)\s+(?:ways?|tips?|reasons?|tricks?|hacks?|secrets?)\b"
    r"|^\s*\d+\s+(?:ways?|tips?|reasons?|tricks?|hacks?|secrets?)\b"
    r"|\b\d+\s+(?:ways?|tips?|reasons?|tricks?|hacks?|secrets?)\s+(?:to|every|that|your|for)\b"
    r")",
    re.IGNORECASE | re.MULTILINE,
)

_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F900-\U0001F9FF]"
)

_WHAT_DO_YOU_THINK_RE = re.compile(
    r"what\s+do\s+you\s+think\??\s*$",
    re.IGNORECASE,
)


# ─── affiliate_mode rules (Bot 8 cold DMs) ───────────────────────────────
# Layered on top of the shared rules. See voice pack "Anti-pillars (never do)".

_AFFILIATE_FAKE_URGENCY_RE = re.compile(
    r"\b(?:"
    r"program\s+(?:is\s+)?closing\s+(?:soon|tomorrow|this\s+week)"
    r"|limited\s+(?:spots?|slots?)\s+(?:left|remaining)"
    r"|only\s+\d+\s+spots?\s+(?:left|open)"
    r"|offer\s+expires\s+(?:today|soon|in\s+\d)"
    r"|last\s+chance\s+to\s+join"
    r")\b",
    re.IGNORECASE,
)

_AFFILIATE_FAKE_EXCLUSIVITY_RE = re.compile(
    r"\b(?:"
    r"hand[- ]picked\s+you\s+from\s+(?:thousands|hundreds)"
    r"|personally\s+selected\s+you"
    r"|only\s+(?:inviting|offering\s+this\s+to)\s+a\s+(?:few|handful|select)"
    r"|exclusive\s+invitation\s+(?:just\s+)?for\s+you"
    r")\b",
    re.IGNORECASE,
)

# "my friend", "I know someone who", and other faux-warmth openers.
_AFFILIATE_FAUX_FRIENDSHIP_RE = re.compile(
    r"\b(?:"
    r"hey\s+my\s+friend"
    r"|dear\s+friend"
    r"|I\s+know\s+someone\s+who\s+(?:needs|loves|would\s+love)"
    r"|I'?m\s+a\s+(?:huge|big)\s+fan"
    r")\b",
    re.IGNORECASE,
)

# Dave Fieldston / disposable-persona references. Bot 8 speaks as
# "the Ominvo team" directly — no persona layer.
_AFFILIATE_PERSONA_RE = re.compile(
    r"\b(?:Dave\s+Fieldston|from\s+Dave\s+at\s+Ominvo|Dave\s+from\s+Ominvo)\b",
    re.IGNORECASE,
)

# Cash-upfront-for-signup framing (ToS violation on most platforms).
_AFFILIATE_CASH_UPFRONT_RE = re.compile(
    r"\b(?:"
    r"\$\d+\s+(?:just\s+)?for\s+signing\s+up"
    r"|pay\s+you\s+\$\d+\s+(?:to|if\s+you)\s+(?:sign|join)"
    r"|cash\s+bonus\s+(?:for|on)\s+signup"
    r")\b",
    re.IGNORECASE,
)


# ─── Per-rule checks ─────────────────────────────────────────────────────

def _check_we_not_i(text: str) -> list[AntiPillarFinding]:
    out: list[AntiPillarFinding] = []
    for m in _SOLO_FOUNDER_RE.finditer(text):
        out.append(AntiPillarFinding(
            rule="we_not_i",
            detail="solo-founder framing; Ominvo speaks as 'we'",
            span=m.group(0)[:80],
        ))
    return out


def _check_us_english(text: str) -> list[AntiPillarFinding]:
    out: list[AntiPillarFinding] = []
    low = text.lower()
    for word in _BRITISH_WORDS:
        if re.search(rf"\b{re.escape(word)}\b", low):
            out.append(AntiPillarFinding(
                rule="us_english",
                detail=f"British spelling {word!r}; US English only",
                span=word,
            ))
    return out


def _check_banned_claims(text: str) -> list[AntiPillarFinding]:
    out: list[AntiPillarFinding] = []
    for m in _BANNED_CLAIM_RE.finditer(text):
        out.append(AntiPillarFinding(
            rule="banned_claim",
            detail="Meta/Trustpilot/Yelp claimed as live; those are coming soon",
            span=m.group(0)[:80],
        ))
    return out


def _check_hype_opening(text: str) -> list[AntiPillarFinding]:
    if _HYPE_OPENING_RE.search(text):
        return [AntiPillarFinding(
            rule="hype_opening",
            detail="hype opener (🚀 / 'Big news:' / 'Excited to announce')",
            span=text[:80],
        )]
    return []


def _check_fake_vulnerability(text: str) -> list[AntiPillarFinding]:
    m = _FAKE_VULNERABILITY_RE.search(text)
    if m:
        return [AntiPillarFinding(
            rule="fake_vulnerability",
            detail="fake-vulnerability intro",
            span=m.group(0)[:80],
        )]
    return []


def _check_listicle(text: str) -> list[AntiPillarFinding]:
    m = _LISTICLE_RE.search(text)
    if m:
        return [AntiPillarFinding(
            rule="ai_listicle",
            detail="AI-listicle phrasing",
            span=m.group(0)[:80],
        )]
    return []


def _check_emoji_stuff(text: str) -> list[AntiPillarFinding]:
    hits = _EMOJI_RE.findall(text)
    if len(hits) >= 3:
        return [AntiPillarFinding(
            rule="emoji_stuff",
            detail=f"{len(hits)} emojis; cap is 2",
            span="".join(hits[:8]),
        )]
    return []


def _check_what_do_you_think(text: str, platform: str) -> list[AntiPillarFinding]:
    if platform.lower() in ("x", "bluesky", "threads") and _WHAT_DO_YOU_THINK_RE.search(text):
        return [AntiPillarFinding(
            rule="no_wdyt",
            detail=f"'what do you think?' sign-off banned on {platform}",
            span="what do you think?",
        )]
    return []


def _check_credibility_quora(text: str, platform: str) -> list[AntiPillarFinding]:
    if platform.lower() != "quora":
        return []
    low = text.lower()
    if not any(tool.lower() in low for tool in NON_OMINVO_ALTERNATIVES):
        return [AntiPillarFinding(
            rule="quora_credibility",
            detail="Quora answer must name one non-Ominvo tool",
            span="(none found)",
        )]
    return []


# ─── shop_mode rule set (Bot 4 dropship, @shopominvo accounts) ──────────
# shop_mode content speaks as a product-discovery channel, NOT as Ominvo.
# The rule set is nearly orthogonal to omin_vo_mode: "we-not-I" is dropped
# (shop content is review-style first-person), but new rules fire against
# fake urgency, fake counts, medical claims, copyright characters, and any
# Ominvo brand leak.

_OMINVO_BRAND_LEAK_RE = re.compile(
    r"(?:"
    r"\bOminvo(?:'s)?\s+(?:review|reputation|dashboard|brand|team|platform|SaaS)\b"
    r"|\breview\s+management\b"
    r"|\breputation\s+management\b"
    r"|\bNoob\s+tier\b|\bChad\s+tier\b|\bGigaChad\s+tier\b"
    r"|(?<!\w)@omin_vo\b"
    r")",
    re.IGNORECASE,
)

_FAKE_URGENCY_RE = re.compile(
    r"(?:"
    r"\bonly\s+\d+\s+left\b"
    r"|\bhurry[,!]?\s+only\s+\d+\b"
    r"|\blast\s+chance\b"
    r"|\b(?:selling|going)\s+out\s+fast\b"
    r"|\bexpires?\s+in\s+\d+\s+(?:min|hour|hr)"
    r"|\b(?:limited|flash)\s+time\s+offer\b"
    r")",
    re.IGNORECASE,
)

_FAKE_COUNT_RE = re.compile(
    r"\b(?:"
    r"\d{1,3}(?:,\d{3})+\+?\s+(?:sold|customers?|users?|happy\s+(?:buyers?|customers?))"
    r"|\d{4,}\+?\s+(?:sold|customers?|users?|happy\s+(?:buyers?|customers?))"
    r"|over\s+\d+(?:k|,000)\s+(?:sold|customers?|users?)"
    r")\b",
    re.IGNORECASE,
)

_MEDICAL_CLAIM_RE = re.compile(
    r"\b(?:"
    r"cures?\s+(?:your|the|all)\s+\w+"
    r"|treats?\s+(?:anxiety|depression|arthritis|cancer|diabetes|chronic\s+pain)"
    r"|diagnoses?\s+\w+"
    r"|FDA[\s-]approved"
    r"|clinically\s+proven\s+to\s+(?:cure|treat|heal)"
    r")\b",
    re.IGNORECASE,
)

# Characters/IP most commonly tripped at Gate 5 but worth a second check in copy.
_COPYRIGHT_CHARACTER_RE = re.compile(
    r"\b(?:"
    r"Mickey\s+Mouse|Minnie\s+Mouse|Donald\s+Duck|Elsa|Anna|Olaf"
    r"|Pikachu|Pok[eé]mon|Mario|Luigi|Sonic\s+the\s+Hedgehog"
    r"|Spider[\s-]?Man|Batman|Superman|Iron\s+Man|Captain\s+America"
    r"|Harry\s+Potter|Hogwarts|Darth\s+Vader|Baby\s+Yoda|Grogu"
    r"|Hello\s+Kitty|Bluey|Paw\s+Patrol"
    r")\b",
    re.IGNORECASE,
)


def _check_ominvo_brand_leak(text: str) -> list[AntiPillarFinding]:
    out: list[AntiPillarFinding] = []
    for m in _OMINVO_BRAND_LEAK_RE.finditer(text):
        out.append(AntiPillarFinding(
            rule="ominvo_brand_leak",
            detail="shop content must not reference Ominvo review-management brand",
            span=m.group(0)[:80],
        ))
    return out


def _check_fake_urgency(text: str) -> list[AntiPillarFinding]:
    m = _FAKE_URGENCY_RE.search(text)
    return [AntiPillarFinding("fake_urgency", "fake scarcity / countdown", m.group(0)[:80])] if m else []


def _check_fake_count(text: str) -> list[AntiPillarFinding]:
    m = _FAKE_COUNT_RE.search(text)
    return [AntiPillarFinding("fake_count", "unverified customer-count claim", m.group(0)[:80])] if m else []


def _check_medical_claims(text: str) -> list[AntiPillarFinding]:
    m = _MEDICAL_CLAIM_RE.search(text)
    return [AntiPillarFinding("medical_claim", "unapproved medical claim", m.group(0)[:80])] if m else []


def _check_copyright_character(text: str) -> list[AntiPillarFinding]:
    m = _COPYRIGHT_CHARACTER_RE.search(text)
    return [AntiPillarFinding("copyright_character", "likely IP violation", m.group(0)[:80])] if m else []


# ─── affiliate_mode per-rule checks ──────────────────────────────────────

def _check_affiliate_fake_urgency(text: str) -> list[AntiPillarFinding]:
    m = _AFFILIATE_FAKE_URGENCY_RE.search(text)
    return [AntiPillarFinding("affiliate_fake_urgency", "manufactured scarcity in a cold DM", m.group(0)[:80])] if m else []


def _check_affiliate_fake_exclusivity(text: str) -> list[AntiPillarFinding]:
    m = _AFFILIATE_FAKE_EXCLUSIVITY_RE.search(text)
    return [AntiPillarFinding("affiliate_fake_exclusivity", "fake 'hand-picked' framing", m.group(0)[:80])] if m else []


def _check_affiliate_faux_friendship(text: str) -> list[AntiPillarFinding]:
    m = _AFFILIATE_FAUX_FRIENDSHIP_RE.search(text)
    return [AntiPillarFinding("affiliate_faux_friendship", "fake warmth with a stranger", m.group(0)[:80])] if m else []


def _check_affiliate_persona(text: str) -> list[AntiPillarFinding]:
    m = _AFFILIATE_PERSONA_RE.search(text)
    return [AntiPillarFinding("affiliate_persona", "Bot 8 speaks as 'Ominvo team', not a named persona", m.group(0)[:80])] if m else []


def _check_affiliate_cash_upfront(text: str) -> list[AntiPillarFinding]:
    m = _AFFILIATE_CASH_UPFRONT_RE.search(text)
    return [AntiPillarFinding("affiliate_cash_upfront", "cash-for-signup violates platform ToS", m.group(0)[:80])] if m else []


# ─── Public API ──────────────────────────────────────────────────────────

def check(text: str, *, platform: str = "", mode: Mode = "omin_vo") -> list[AntiPillarFinding]:
    """Run every rule for the chosen mode; return the list of findings.

    mode="omin_vo"   — default; enforces the Ominvo brand voice pack.
    mode="shop"      — for Bot 4's @shopominvo content; different rule set.
    mode="affiliate" — for Bot 8 cold DMs; adds the outreach-specific
                       anti-pillars (fake urgency/exclusivity/persona,
                       cash-for-signup) on top of the brand rules.
    """
    findings: list[AntiPillarFinding] = []
    # Rules shared by every mode.
    findings += _check_us_english(text)
    findings += _check_hype_opening(text)
    findings += _check_fake_vulnerability(text)
    findings += _check_listicle(text)
    findings += _check_emoji_stuff(text)
    findings += _check_what_do_you_think(text, platform)

    if mode == "omin_vo":
        findings += _check_we_not_i(text)
        findings += _check_banned_claims(text)
        findings += _check_credibility_quora(text, platform)
    elif mode == "shop":
        # Shop content speaks as a product-discovery channel. "we" vs "I"
        # is a non-issue — reviews are first person by nature.
        findings += _check_ominvo_brand_leak(text)
        findings += _check_fake_urgency(text)
        findings += _check_fake_count(text)
        findings += _check_medical_claims(text)
        findings += _check_copyright_character(text)
    elif mode == "affiliate":
        # Cold DMs from Bot 8. Ominvo brand voice applies (we-not-I, banned
        # claims), plus the outreach-specific anti-pillars below.
        findings += _check_we_not_i(text)
        findings += _check_banned_claims(text)
        findings += _check_affiliate_fake_urgency(text)
        findings += _check_affiliate_fake_exclusivity(text)
        findings += _check_affiliate_faux_friendship(text)
        findings += _check_affiliate_persona(text)
        findings += _check_affiliate_cash_upfront(text)
    return findings


def passes(text: str, *, platform: str = "", mode: Mode = "omin_vo") -> bool:
    return not check(text, platform=platform, mode=mode)


def summarize(findings: Iterable[AntiPillarFinding]) -> str:
    items = list(findings)
    if not items:
        return "OK"
    return "; ".join(f"{f.rule}: {f.span}" for f in items)


__all__ = [
    "AntiPillarFinding",
    "Mode",
    "NON_OMINVO_ALTERNATIVES",
    "check",
    "passes",
    "summarize",
]
