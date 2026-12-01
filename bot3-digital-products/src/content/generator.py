"""Curry-book structured content generator.

Structure per product:
  intro hook (1 chapter)
  5–7 content chapters, each with: subhead, 3–5 subsections, action-steps block, 1–2 visuals, pull-quote
  resources index (final chapter)

Groq produces the outline + each chapter. Deterministic fallback keeps
the pipeline green pre-Groq.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict

from shared.config import get, is_placeholder
from shared.logging import get_logger

from src.research import NicheInsights

log = get_logger("bot3.content")


@dataclass
class Chapter:
    heading: str
    body: str
    action_steps: list[str]
    pull_quote: str | None = None


@dataclass
class ProductContent:
    title: str
    niche: str
    chapters: list[Chapter]
    resources: list[dict]

    def word_count(self) -> int:
        return sum(len(c.body.split()) for c in self.chapters)

    def to_json(self) -> dict:
        d = asdict(self)
        return d


def _template(title: str, insights: NicheInsights) -> ProductContent:
    chapters = [
        Chapter(
            heading="Why this book exists",
            body=(
                f"If you're here, you've already seen the surface of {insights.niche}. "
                f"You've read the templates, you've bought the courses. And yet — something is missing."
            ),
            action_steps=["Write down the one outcome you want from this book", "Commit to 30 minutes a day for 2 weeks"],
            pull_quote="The gap isn't information. It's architecture.",
        ),
    ]
    for i, gap in enumerate(insights.gaps or ["Clarity", "Depth", "System"], start=1):
        chapters.append(Chapter(
            heading=f"Chapter {i}: {gap}",
            body=(
                f"In this chapter we examine {gap.lower()} as the lever that moves the entire {insights.niche} outcome. "
                f"We draw on how top sellers in this space fail at it, and how you'll fix it in under an hour."
            ),
            action_steps=[f"Do the {gap.lower()} audit on page X", "Write the one-line fix", "Set a review date"],
            pull_quote=None,
        ))
    chapters.append(Chapter(
        heading="Resources + next steps",
        body="Everything we cited. Where to go next. Who to follow.",
        action_steps=["Save this index somewhere you'll see weekly"],
        pull_quote=None,
    ))
    return ProductContent(
        title=title, niche=insights.niche, chapters=chapters,
        resources=[{"name": t, "url": ""} for t in insights.competitor_titles[:5]],
    )


def _llm(title: str, insights: NicheInsights) -> ProductContent | None:
    if is_placeholder(get("GROQ_API_KEY")):
        return None
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return None
    prompt = (
        f"You are a premium nonfiction author writing in the style of a methodical, visual-heavy, "
        f"data-backed guide (think Stephen Curry's book model). Product title: {title}. "
        f"Niche: {insights.niche}. Gaps to address: {insights.gaps}. "
        'Return JSON {"chapters":[{"heading":"...","body":"300-500 words","action_steps":["...","..."],"pull_quote":"..."}, ...]}. '
        "Exactly 7 chapters total: 1 intro hook, 5 content chapters, 1 resources index. "
        "Each body 300–500 words, concrete, cite examples."
    )
    try:
        out = complete_json(prompt, max_tokens=4000) or {}
        chapters = [
            Chapter(
                heading=c["heading"], body=c["body"],
                action_steps=list(c.get("action_steps", [])),
                pull_quote=c.get("pull_quote"),
            )
            for c in out.get("chapters", [])
        ]
        if len(chapters) < 5:
            return None
        return ProductContent(
            title=title, niche=insights.niche, chapters=chapters,
            resources=[{"name": t, "url": ""} for t in insights.competitor_titles[:5]],
        )
    except Exception as e:  # noqa: BLE001
        log.warning("llm content gen failed: %s", e)
        return None


def generate_content(title: str, insights: NicheInsights) -> ProductContent:
    return _llm(title, insights) or _template(title, insights)
