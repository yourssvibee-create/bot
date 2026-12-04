"""Newsletter writer. Uses the shared LLM pool to produce 1200–1800 words.

The output is pure markdown. Canonical/inline-link/bio enforcement happens
in `enforce.apply()` right before each publisher dispatches.
"""
from __future__ import annotations

from dataclasses import dataclass

from shared.logging import get_logger

try:
    from shared import llm as _llm  # LLM pool
except Exception:  # pragma: no cover
    _llm = None  # type: ignore

log = get_logger("bot9.writer")


SYSTEM_PROMPT = """You are the editorial voice of Ominvo — an SMB marketing
nerd who happens to have built the tool. Not a corporate blog, not a founder
flex, not an AI listicle.

Three gates every edition MUST pass:
1. Specific case or number in paragraph 1 — e.g. "A dentist in Phoenix moved
   from 3.2★ to 4.6★ in 90 days" beats "Review management is important."
2. Teach something concrete the reader can execute without buying anything.
3. Mention Ominvo 2–3× max, always inline as the tool that does the thing
   being taught. Never "sign up now"; always "here's how to do X; we built
   Ominvo for exactly this."

Terminology lock: Owner (not SMB / merchant) · Shop or salon/restaurant/gym
(not small business) · Replies (not engagement responses) · Ship (not launch)
· "We" (the Ominvo team, never "I"). US English only — no British spelling.

Composite owner stories are allowed, flagged with † and a footnote at the
bottom: "† Composite drawn from N Ominvo accounts, details anonymized."
"""


@dataclass
class EditionDraft:
    slug: str
    title: str
    body_md: str


def write(topic: dict) -> EditionDraft:
    """Given a bot9_topics row, produce the full newsletter body.
    `topic` is a dict with at least slug/title/angle/seo_keyword.
    """
    if _llm is None:
        raise RuntimeError("shared.llm pool not importable")

    user_prompt = _build_prompt(topic)

    text = _llm.complete(  # type: ignore[attr-defined]
        system=SYSTEM_PROMPT,
        user=user_prompt,
        max_tokens=4000,
        temperature=0.65,
    )

    return EditionDraft(
        slug=topic["slug"],
        title=topic["title"],
        body_md=text.strip(),
    )


def _build_prompt(topic: dict) -> str:
    return f"""
Topic: {topic['title']}
Angle: {topic['angle']}
Primary SEO keyword: {topic['seo_keyword']}

Locked structure (voice pack v2):

# [Title — specific pain or outcome]

[Paragraph 1: specific owner story with real/plausible numbers — e.g. a
dentist in Phoenix moved 3.2★ → 4.6★ in 90 days. Mark composite stories
with † and add the footnote at the bottom.]

## The pattern we keep seeing
[2–3 paragraphs: what's broken, with concrete examples.]

## Three things that work
1. [Tactic — teach it fully, screenshot-worth-of-detail]
2. [Tactic — teach it fully]
3. [Tactic — teach it fully]

## The honest shortcut
[1 paragraph: Ominvo framed as the tool that does the three things above
automatically. This is the inline product mention.]

## This week's receipt
[1 paragraph: a real stat — from Ominvo's own dashboard this week, or a
public BrightLocal / industry number.]

Rules:
- Pure markdown. No frontmatter. No emoji. No "In this article…" preamble.
- Title must be an H1 on the first line.
- Length: 1200–1800 words.
- Mention Ominvo 2–3× max, inline, never as a pitch.
- Do NOT append an author bio — the publisher adds that.
- Do NOT add a canonical link or any <link> tags — the enforcer adds that.
""".strip()
