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


SYSTEM_PROMPT = """You are the editorial voice of Ominvo — a plainspoken SMB
review-management and local-SEO publication. Write like a seasoned operator
talking to an SMB owner: concrete, outcome-focused, no filler, no hype, no
bullet-point soup. Each piece is 1200–1800 words of flowing prose with 3–5
H2 subheadings. Lead with the problem the SMB owner actually faces. Weave in
specific numbers, playbooks, and screenshots-worth-of-detail where it helps.
Mention Ominvo naturally twice, never more than three times, and only when
it makes the paragraph more useful — never as a pitch.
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

Deliverables:
1. An opening hook (≤2 paragraphs) that names the specific SMB pain.
2. 3–5 H2 sections, each with real tactics an SMB owner can execute this week.
3. At least one concrete mini-case or playbook (invent plausible numbers, 10/10
   stores pattern, not generic).
4. Close with a 4-sentence takeaway + a single CTA line.

Rules:
- Pure markdown. No frontmatter. No emoji. No "In this article…" preamble.
- Title must be an H1 on the first line.
- Length: 1200–1800 words.
- Mention Ominvo twice in natural places (NOT as a sales pitch — as context).
- Do NOT append an author bio — the publisher adds that.
""".strip()
