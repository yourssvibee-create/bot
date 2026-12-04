"""Generate 3-touch pitch bodies with one concrete reference, or SKIP.

Voice-pack rules (bot14):
  * Name ONE specific thing from the creator's last 7 days of content.
  * Map link in first 3 lines; no agency preamble.
  * Low-friction CTA with exit ramp.

Returns a `PitchBody` for each touch (1, 2, 3) or None if Groq cannot find a
concrete reference. Callers must treat None as SKIP and never fall back to
generic flattery — anti_pillar_check enforces this.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from shared.logging import get_logger

from src import llm

log = get_logger("bot14.pitch.generator")

_PERSONALITY_NAMES = {
    "face_to_face": "face-to-face",
    "troll":        "troll",
    "chase":        "chase",
    "height_climb": "height-climb",
}


@dataclass(frozen=True)
class PitchBody:
    subject: str
    body: str
    reference_used: str
    touch_no: int
    channel: str  # "email" | "twitch_whisper"


def _confidence(reference: str | None) -> float:
    """Heuristic: a reference must be a concrete noun-phrase, not boilerplate."""
    if not reference:
        return 0.0
    if any(bad in reference.lower() for bad in ("love your content", "great channel", "big fan")):
        return 0.1
    # cheap signal: contains a date-ish token, a numeric, a title-cased proper noun, or @handle
    import re
    hits = 0
    if re.search(r"\b(mon|tue|wed|thu|fri|sat|sun)\w*", reference.lower()):
        hits += 1
    if re.search(r"\d", reference):
        hits += 1
    if re.search(r"\b[A-Z][a-z]+ [A-Z][a-z]+\b", reference):
        hits += 1
    if "@" in reference or "stream" in reference.lower() or "vod" in reference.lower():
        hits += 1
    return min(1.0, 0.4 + 0.2 * hits)


def _mine_reference(creator_handle: str, recent_content: Iterable[dict]) -> str | None:
    """Ask the LLM for ONE concrete reference from last-7d items.

    recent_content: iterable of {"ts", "title", "url", "kind"} dicts.
    """
    items = list(recent_content)[:12]
    if not items:
        return None
    bullets = "\n".join(
        f"- [{it.get('kind','?')}] {it.get('title','')} ({it.get('ts','')})" for it in items
    )
    prompt = (
        f"Creator: {creator_handle}\n"
        f"Last 7 days of their public content:\n{bullets}\n\n"
        "Pick ONE concrete, specific detail (an exact moment, number, guest, or event)"
        " a modder could reference in a pitch. Return just that detail in <=18 words."
        " If nothing concrete stands out, return exactly: SKIP"
    )
    out = llm.draft(prompt).text.strip()
    if out.upper().startswith("SKIP") or len(out) < 8:
        return None
    return out


def generate_touch(
    *,
    creator: dict,
    map_row: dict,
    personality: str,
    recent_content: Iterable[dict],
    touch_no: int,
    channel: str = "email",
) -> PitchBody | None:
    assert touch_no in (1, 2, 3), touch_no
    assert channel in ("email", "twitch_whisper"), channel
    assert personality in _PERSONALITY_NAMES, personality

    handle = creator.get("handle") or creator.get("display_name") or "there"
    region = map_row.get("region") or "Los Santos"
    pname = _PERSONALITY_NAMES[personality]
    link = map_row.get("rsc_url") or ""

    ref = _mine_reference(handle, recent_content)
    conf = _confidence(ref)
    if ref is None or conf < 0.9:
        log.info("skip_pitch_no_reference", extra={"handle": handle, "conf": conf})
        return None

    if channel == "twitch_whisper":
        body = (
            f"yo {handle} — built a {pname} GTA race in {region}, thought you'd dig it.\n\n"
            f"{link}\n\n"
            "no pressure, just thought it'd fit your style."
        )
        return PitchBody(subject="", body=body, reference_used=ref, touch_no=touch_no, channel=channel)

    if touch_no == 1:
        subject = f"Built you a {pname} race in {region}"
        body = (
            f"Hey {handle} — saw your {ref}.\n\n"
            f"Built you a {pname} map in {region}.\n\n"
            f"Social Club: {link}\n\n"
            "If you wanna run it on stream, it's yours. If not, no worries."
        )
    elif touch_no == 2:
        subject = f"Re: Built you a {pname} race in {region}"
        body = (
            f"Noticed your {ref}.\n\n"
            f"Can tweak this map for that format if useful — shorter laps, no weapons.\n\n"
            "Reply if you want the custom cut. Otherwise, consider this the last nudge."
        )
    else:
        subject = "Final nudge"
        body = (
            "If none of this fits, no stress.\n\n"
            "If you ever want a map built for a specific stream or video idea in future, "
            "hit me up — I do this fast."
        )
    return PitchBody(subject=subject, body=body, reference_used=ref, touch_no=touch_no, channel=channel)


__all__ = ["PitchBody", "generate_touch"]
