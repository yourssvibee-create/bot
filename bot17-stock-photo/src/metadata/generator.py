"""Title + keyword set generator.

Marketplace requirements:
  - Title: ≤100 chars, buyer-readable, keyword-rich, no all-caps, no model-release-implying words.
  - Keywords: 25–50 (we aim for 40) — mix of literal subject terms, concept terms,
    adjectives, color/palette terms, buyer-intent terms ("background", "banner-ready").
  - Category tag: one of config.CATEGORIES.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from shared.llm import score_json
from shared.logging import get_logger

log = get_logger("bot17.metadata")

_TARGET_KW = 40
_MIN_KW = 25
_MAX_KW = 50


@dataclass
class ImageMetadata:
    title: str
    keywords: list[str] = field(default_factory=list)
    category: str = "concept"
    ok: bool = True
    notes: str = ""


_PROMPT = """Write stock-photo metadata for this image. Output strict JSON only.

Concept: {title}
Category: {category}
Angle: {angle}
Palette: {palette}
Prompt used: {prompt}

Rules:
- "title" ≤100 chars, buyer-readable, keyword-rich, Title Case. No all-caps.
  No "photo of", no model names, no emoji.
- "keywords": array of 40 single-word or short-phrase (≤3 words) terms.
  Mix: literal subject, concept, mood, color, composition, commercial-use intent
  (e.g. "background", "banner", "copyspace"). Lowercase. No duplicates. No #hashtags.
- "category": one of ["business","lifestyle","isolated","abstract","concept"].

JSON schema:
{{"title": "...", "keywords": ["..."], "category": "..."}}"""


def build_metadata(concept_title: str, category: str, angle: str, palette: str, prompt: str) -> ImageMetadata:
    try:
        raw = score_json(
            _PROMPT.format(title=concept_title, category=category, angle=angle,
                           palette=palette, prompt=prompt[:400]),
            schema_hint={"title": "str", "keywords": "list", "category": "str"},
        )
    except Exception as e:
        log.warning("bot17.metadata.llm_fail", extra={"err": str(e)})
        return _fallback(concept_title, category, angle, palette, note=f"llm_fail:{e}")

    title = _normalize_title(str(raw.get("title") or concept_title))
    kws = _clean_keywords(raw.get("keywords") or [], concept_title, angle, palette)
    cat = str(raw.get("category") or category).lower().strip()
    if cat not in ("business", "lifestyle", "isolated", "abstract", "concept"):
        cat = category

    ok = bool(title) and len(title) <= 100 and _MIN_KW <= len(kws) <= _MAX_KW
    return ImageMetadata(title=title, keywords=kws, category=cat, ok=ok,
                         notes="" if ok else f"title_len={len(title)} kw_n={len(kws)}")


# ─── Helpers ─────────────────────────────────────────────────────────────
def _normalize_title(t: str) -> str:
    t = re.sub(r"\s+", " ", t).strip().strip('"').strip("'")
    if t.isupper():
        t = t.title()
    return t[:100]


def _clean_keywords(raw: list, concept: str, angle: str, palette: str) -> list[str]:
    seen: set[str] = set()
    out: list[str] = []
    for k in raw:
        if not isinstance(k, str):
            continue
        k = k.lower().strip().lstrip("#").strip()
        k = re.sub(r"[^a-z0-9 \-]+", "", k)
        if not k or len(k) > 40 or k in seen:
            continue
        seen.add(k)
        out.append(k)
    # Pad to _MIN_KW using deterministic seeds so the LLM shortfall still ships.
    pad = [concept.lower(), angle, palette, "stock", "copyspace", "high-resolution",
           "commercial-use", "royalty-free", "background", "banner"]
    for p in pad:
        p = p.lower().strip()
        if not p or p in seen:
            continue
        seen.add(p)
        out.append(p)
        if len(out) >= _TARGET_KW:
            break
    return out[:_MAX_KW]


def _fallback(title: str, category: str, angle: str, palette: str, note: str) -> ImageMetadata:
    base = [title.lower(), category, angle, palette, "stock", "background",
            "commercial-use", "royalty-free", "copyspace", "banner", "high-resolution"]
    seen: set[str] = set()
    kws: list[str] = []
    for k in base:
        k = k.lower().strip()
        if k and k not in seen:
            seen.add(k); kws.append(k)
    while len(kws) < _MIN_KW:
        kws.append(f"kw{len(kws)}")
    return ImageMetadata(title=title[:100].title(), keywords=kws, category=category,
                         ok=False, notes=note)
