"""Turn a GateDecision into a finished Fiverr gig spec built to the
Bot 14 playbook (see src.gig_builder.playbook).

Output fields match the columns of bot14_gigs AND the input of
src.fiverr.playwright_dashboard.GigSpec, so this spec feeds both the
DB write and the Playwright flow with no re-mapping.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from src.assurance.gate import GateDecision
from src.gig_builder import playbook as PB
from src.llm import draft


@dataclass
class GigSpec:
    title: str
    description_md: str
    tags: list[str]
    packages: dict[str, Any]
    faqs: list[dict[str, str]]
    requirements: list[dict[str, Any]] = field(default_factory=list)
    category: str = ""
    subcategory: str = ""
    service_type: str | None = None
    provider_used: str = ""


# ─── Prompt ──────────────────────────────────────────────────────────────
_SYSTEM = f"""You are an expert Fiverr gig copywriter in late 2026. Write
gigs that mirror the architecture of Top Rated and Pro sellers:

TITLE (<= {PB.TITLE_MAX} chars, target <= {PB.TITLE_TARGET_SOFT}):
  Formula: "I will {{specific deliverable + platform/tool}} for {{niche}} {{outcome}}"
  * Front-load the primary 2-3 word keyword immediately after "I will".
  * Add ONE secondary modifier (platform OR industry OR turnaround).
  * No fluff adjectives ({', '.join(PB.TITLE_BANNED_ADJECTIVES[:6])}, ...).
  * Never repeat a word. Full promise must be visible in {PB.TITLE_TARGET_SOFT} chars.

TAGS (exactly {PB.TAG_COUNT}, each <= {PB.TAG_MAX_LEN} chars, lowercase, no #):
  Layer 1 (2 tags): core service noun buyers type.
  Layer 2 (2 tags): platform / technical context (tool, standard, format).
  Layer 3 (1 tag):  problem / outcome pain point.

DESCRIPTION (markdown, <= {PB.DESCRIPTION_MAX} chars TOTAL, 5 parts):
  1. Hook (1 line): restate outcome + niche. No flowery intro.
  2. ## What you get — 3-5 bullets of specific deliverables.
  3. ## Why me — 1-2 lines of believable proof, no fake certs.
  4. ## Process — 3 numbered steps (Order -> Brief -> Deliver).
  5. CTA (1 line): "Message me first" or "Choose a package to get started".

PACKAGES (3 tiers: basic, standard, premium). Each has
  {{ "name": 1-2 words, "desc": <=100 chars, "delivery_days": int,
     "revisions": int, "price": int, "deliverables": ["..."] }}
  Price multipliers off the suggested competitor median:
    basic 0.85x · standard 1.75x · premium 3.5x
  Package names from: Starter/Growth/Pro, Basic/Standard/Premium,
                      Essential/Advanced/Enterprise.

FAQS (3-7 entries): pre-empt the questions that would otherwise become
pre-order messages. Each entry {{"question","answer"}}.

REQUIREMENTS (3-5 entries): what the buyer must provide. Each entry
{{"text","required"}}. First one is always "What is the outcome you want?".

Return STRICT JSON only, no prose, no fences, these fields:
  title, description_md, tags, packages, faqs, requirements
"""


def _prompt(d: GateDecision) -> str:
    cat_pb = PB.for_category(d.category)
    hint = f"\nCategory-specific guidance: {cat_pb.title_hint}" if cat_pb else ""
    b = d.bundle
    winning_titles = (b.winning_titles if b else [])[:5]
    winning_tags = (getattr(b, "winning_tags", None) or [])[:10] if b else []
    comp_descs = (getattr(b, "description_samples", None) or [])[:3] if b else []
    tt_hooks = (getattr(b, "tiktok_hooks", None) or [])[:5] if b else []
    tt_caps = (getattr(b, "tiktok_captions", None) or [])[:5] if b else []
    tt_tags = (getattr(b, "tiktok_hashtags", None) or [])[:10] if b else []
    fb_hooks = (getattr(b, "fb_ad_hooks", None) or [])[:4] if b else []
    fb_copy = (getattr(b, "fb_ad_copy", None) or [])[:4] if b else []
    pin_titles = (getattr(b, "pinterest_titles", None) or [])[:6] if b else []
    ig_hooks = (getattr(b, "instagram_hooks", None) or [])[:4] if b else []
    ig_caps = (getattr(b, "instagram_captions", None) or [])[:4] if b else []
    pkg = d.suggested_packages or {}

    parts = [
        f"Category: {d.category}",
        f"Suggested price corridor (USD): basic {pkg.get('basic', {}).get('price', '?')}, "
        f"standard {pkg.get('standard', {}).get('price', '?')}, "
        f"premium {pkg.get('premium', {}).get('price', '?')}.",
    ]
    if winning_titles:
        parts.append("Winning competitor titles observed on Fiverr for this category:\n- "
                     + "\n- ".join(winning_titles))
    if winning_tags:
        parts.append("Tags that frequently appear on top-ranked gigs: "
                     + ", ".join(winning_tags))
    if comp_descs:
        parts.append("Description opening lines from winning competitor gigs (pattern — do NOT copy):\n- "
                     + "\n- ".join(comp_descs))
    if tt_hooks:
        parts.append("High-performing TikTok hook phrases about this service "
                     "(adapt tone, not wording, into the gig description hook):\n- "
                     + "\n- ".join(tt_hooks))
    elif tt_caps:
        parts.append("TikTok captions trending for this service (tonal reference only):\n- "
                     + "\n- ".join(tt_caps))
    if tt_tags:
        parts.append("Related TikTok hashtags — signal what buyers are talking about: "
                     + ", ".join("#" + h for h in tt_tags))
    if fb_hooks or fb_copy:
        lines = fb_hooks + [c for c in fb_copy if c not in fb_hooks][: max(0, 6 - len(fb_hooks))]
        parts.append("Facebook Ads Library — live ad copy currently paying for impressions on this service "
                     "(these phrases convert; adapt tone, don't copy):\n- "
                     + "\n- ".join(lines))
    if pin_titles:
        parts.append("Pinterest pin titles ranking for this service "
                     "(tight, SEO-shaped — great source for gig image overlay copy):\n- "
                     + "\n- ".join(pin_titles))
    if ig_hooks or ig_caps:
        lines = ig_hooks + [c for c in ig_caps if c not in ig_hooks][: max(0, 5 - len(ig_hooks))]
        parts.append("Instagram hashtag captions trending for this service "
                     "(tonal reference only):\n- " + "\n- ".join(lines))
    parts.append(hint.strip() if hint.strip() else "")
    parts.append("\nWrite an on-brand, believable solo-seller gig that follows the "
                 "architecture exactly. Use the inspiration above as reference for tone, "
                 "pricing, and tag choice — never copy text verbatim.")
    return "\n\n".join(p for p in parts if p)


# ─── Public API ──────────────────────────────────────────────────────────
def generate(decision: GateDecision) -> GigSpec:
    d = draft(_prompt(decision), system=_SYSTEM, prefer="groq")
    data = _parse(d.text)
    spec = GigSpec(
        title=_sanitize_title(
            data.get("title") or decision.suggested_title or f"I will deliver {decision.category}",
        ),
        description_md=_cap(data.get("description_md") or "", PB.DESCRIPTION_MAX),
        tags=_sanitize_tags(data.get("tags") or []),
        packages=_sanitize_packages(data.get("packages"), decision.suggested_packages),
        faqs=_sanitize_faqs(data.get("faqs") or []),
        requirements=_sanitize_requirements(data.get("requirements") or []),
        category=decision.category,
        provider_used=d.provider,
    )
    return spec


# ─── Sanitizers (defense in depth against LLM drift) ─────────────────────
def _sanitize_title(t: str) -> str:
    t = str(t).strip()
    for banned in PB.TITLE_BANNED_ADJECTIVES:
        t = re.sub(rf"\b{banned}\b\s*", "", t, flags=re.I)
    t = re.sub(r"\s+", " ", t)[: PB.TITLE_MAX]
    if not t.lower().startswith("i will"):
        t = f"I will {t}"
    return t[: PB.TITLE_MAX]


def _sanitize_tags(raw: list[Any]) -> list[str]:
    tags = []
    seen = set()
    for t in raw:
        s = str(t).lower().lstrip("#").strip()[: PB.TAG_MAX_LEN]
        if s and s not in seen:
            tags.append(s)
            seen.add(s)
    # Pad or trim to exactly 5.
    return (tags + ["service", "custom", "pro", "fast", "quality"])[: PB.TAG_COUNT]


def _sanitize_packages(pkg: Any, fallback: dict[str, Any] | None) -> dict[str, Any]:
    pkg = pkg if isinstance(pkg, dict) else {}
    fallback = fallback or {}
    out: dict[str, Any] = {}
    for tier in ("basic", "standard", "premium"):
        formula = PB.TIER_FORMULA[tier]
        fb = fallback.get(tier) or {}
        pk = pkg.get(tier) or {}
        out[tier] = {
            "name": str(pk.get("name") or formula["name_options"][0])[:20],
            "desc": str(pk.get("desc") or pk.get("description") or "")[: formula["description_chars"]],
            "delivery_days": int(pk.get("delivery_days") or formula["delivery_days"]),
            "revisions": int(pk.get("revisions") or formula["revisions"]),
            "price": int(pk.get("price") or fb.get("price") or 25),
            "deliverables": list(pk.get("deliverables") or []),
        }
    return out


def _sanitize_faqs(raw: list[Any]) -> list[dict[str, str]]:
    out: list[dict[str, str]] = []
    for item in raw[: PB.FAQ_MAX]:
        if not isinstance(item, dict):
            continue
        q = str(item.get("question") or "").strip()[:200]
        a = str(item.get("answer") or "").strip()[:500]
        if q and a:
            out.append({"question": q, "answer": a})
    return out


def _sanitize_requirements(raw: list[Any]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for item in raw[:5]:
        if isinstance(item, dict):
            text = str(item.get("text") or item.get("question") or "").strip()[:300]
            if text:
                out.append({"text": text, "required": bool(item.get("required", True))})
    if not out:
        out = [{"text": r["text"], "required": r["required"]} for r in PB.REQUIREMENT_ARCHETYPE[:3]]
    return out


def _cap(text: str, limit: int) -> str:
    text = str(text)
    if len(text) <= limit:
        return text
    return text[: limit - 1].rstrip() + "…"


def _parse(text: str) -> dict[str, Any]:
    m = re.search(r"\{[\s\S]*\}", text)
    if not m:
        return {}
    try:
        return json.loads(m.group(0))
    except json.JSONDecodeError:
        cleaned = re.sub(r",\s*([\}\]])", r"\1", m.group(0))
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return {}
