"""Per-marketplace listing metadata.

Rules from voice pack:
  * Title use-case front-loaded in first 30 chars (mobile crop floor).
  * Mood descriptors in description (buyer-search vocabulary).
  * Honest tempo + length in metadata.
  * Never "AI-generated" in AudioJungle title; disclosed in metadata only.
  * Groq rewrites per platform — no duplicate titles across marketplaces.
"""
from __future__ import annotations

from dataclasses import dataclass
from hashlib import sha256

from shared.db import fetch_all
from shared.logging import get_logger

from src import llm

log = get_logger("bot16.metadata")

_MAX_TITLE = 30
_TAG_LIMITS = {"audiojungle": 15, "pond5": 20, "bandcamp": 10, "gumroad": 8}


@dataclass(frozen=True)
class Listing:
    marketplace: str
    title: str
    description: str
    tags: list[str]


def _approved_use_cases() -> set[str]:
    return {r["use_case"].lower() for r in fetch_all("SELECT use_case FROM bot16_use_case_allowlist")}


def _approved_moods() -> set[str]:
    return {r["mood"].lower() for r in fetch_all("SELECT mood FROM bot16_mood_tag_allowlist")}


def _frontload_title(use_case: str, mood: str, length_seconds: int) -> str:
    base = f"{use_case.title()} {mood.title()} {length_seconds}s"
    if len(base) <= _MAX_TITLE:
        return base
    base = f"{use_case.title()} {mood.title()}"
    if len(base) <= _MAX_TITLE:
        return base
    return base[:_MAX_TITLE].rstrip()


def _bandcamp_title(mood: str, length_seconds: int) -> str:
    return f"{mood.title()} — {length_seconds}s (Royalty-Free)"


def _description(marketplace: str, use_case: str, mood: str, bpm: int,
                 length_seconds: int, instrumentation: str, source: str,
                 loopable: bool) -> str:
    disclosure = ""
    if marketplace in ("audiojungle", "pond5") and source in ("suno", "stable_audio"):
        disclosure = "\n\nAI-assisted composition; original work, licensed for commercial use."

    seed = (
        f"Marketplace={marketplace}. Use case={use_case}. Mood={mood}. BPM={bpm}. "
        f"Length={length_seconds}s. Instrumentation={instrumentation}. "
        f"Loopable={loopable}. Write a buyer-first {marketplace} description: "
        "first paragraph lists 3-5 concrete use cases; second paragraph mood + "
        "instrumentation + tempo; final line mentions royalty-free licensing. "
        "150-350 words. No hype. No 'perfect for everything'."
    )
    body = llm.draft(seed).text.strip()
    return body + disclosure


def _tags(marketplace: str, use_case: str, mood: str, instrumentation: str) -> list[str]:
    cap = _TAG_LIMITS.get(marketplace, 10)
    base = [use_case, mood, f"{use_case} background", instrumentation, "royalty free",
            "commercial use", "loopable", "stock music"]
    seen = set()
    out: list[str] = []
    for t in base:
        t = t.lower().strip()
        if t and t not in seen:
            seen.add(t)
            out.append(t)
        if len(out) >= cap:
            break
    return out


def generate(
    *,
    marketplace: str,
    use_case: str,
    mood: str,
    bpm: int,
    length_seconds: int,
    instrumentation: str,
    source: str,
    loopable: bool,
) -> Listing | None:
    marketplace = marketplace.lower()
    if use_case.lower() not in _approved_use_cases():
        log.info("reject_use_case", extra={"use_case": use_case})
        return None
    if mood.lower() not in _approved_moods():
        log.info("reject_mood", extra={"mood": mood})
        return None
    if marketplace == "bandcamp":
        title = _bandcamp_title(mood, length_seconds)
    else:
        title = _frontload_title(use_case, mood, length_seconds)
    desc = _description(marketplace, use_case, mood, bpm, length_seconds,
                        instrumentation, source, loopable)
    tags = _tags(marketplace, use_case, mood, instrumentation)
    return Listing(marketplace=marketplace, title=title, description=desc, tags=tags)


def title_duplicate(marketplace: str, title: str) -> bool:
    """Reject identical titles across marketplaces."""
    rows = fetch_all(
        "SELECT marketplace FROM bot16_track_listings WHERE title = %s", (title,)
    )
    for r in rows:
        if r["marketplace"] != marketplace:
            return True
    return False


def body_sha(desc: str) -> str:
    return sha256(desc.encode()).hexdigest()[:16]


__all__ = ["Listing", "generate", "title_duplicate", "body_sha"]
