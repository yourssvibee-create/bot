"""Six hook variants per product.

Each product goes through Groq once; the algorithm (TikTok / IG) picks the
winner over 48h. Dead hooks (<100 views/24h) get content-killed; winners
(>1k views/24h) get three fresh variants.

Hook families (all six are produced per product, in order):

  1. pain_visible    — "If your back hurts after 2 hours at your desk…"
  2. outcome_tease   — "Watched this cleaner remove 3 years of grime in 11 seconds"
  3. curiosity_gap   — "The reason pro groomers use THIS instead of regular brushes"
  4. controversy     — "Amazon is pissed this is $14 cheaper here"
  5. visual_break    — 1.5s of pure visual before any words land (returns a
                       SHOT DIRECTION, not a copy line)
  6. question        — "Why does nobody talk about this?"

Catfish rules (the first two seconds show RESULT, product reveal at 8–12s)
are enforced by the voiceover prompt and by downstream video rendering —
this module only produces the hook copy + shot direction.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, asdict
from typing import Literal

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.content.hooks")


HookFamily = Literal[
    "pain_visible", "outcome_tease", "curiosity_gap",
    "controversy", "visual_break", "question",
]

HOOK_FAMILIES: tuple[HookFamily, ...] = (
    "pain_visible", "outcome_tease", "curiosity_gap",
    "controversy", "visual_break", "question",
)


@dataclass(frozen=True)
class Hook:
    family: HookFamily
    opener: str              # the first 1-2 seconds of copy / shot direction
    voiceover: str           # the 15–30s spoken line that follows
    objection_handler: str   # the caption line that ships below the video
    product_reveal_sec: float = 10.0  # when the product itself first appears

    def to_json(self) -> dict:
        return asdict(self)


_SYSTEM_PROMPT = """You are a performance creative for a dropship product
discovery channel (@shopominvo). You are NOT writing for a brand — you are
writing for the algorithm. Every variant speaks as a viewer who found a
product, not as the brand selling it.

CATFISH RULE (non-negotiable): the first 2 seconds show the RESULT (clean
surface, calm dog, pain relieved). The product itself reveals at 8–12
seconds, when the viewer is committed.

Produce ONE hook of family "{family}". Return strict JSON only, shape:
  {{"opener": "<2-sec text or shot direction>",
    "voiceover": "<15-30 sec spoken line>",
    "objection_handler": "<caption line ending with 'link in bio'>"}}

HARD DO-NOTS:
- Never claim medical cures / treatments / FDA approval.
- Never fake urgency ("only 2 left", "selling out fast").
- Never fake customer counts ("10,000+ sold").
- Never name Ominvo or review management — this channel is product only.
- Never fabricate testimonials or before/afters the product didn't produce.
- Never reference copyrighted characters (Disney, Marvel, Pokémon, etc.).

Hook-family guidance:
- pain_visible: open with the viewer's pain in specific, bodily terms.
- outcome_tease: show the result-already-happening in the first words.
- curiosity_gap: name an insider tactic the viewer doesn't know yet.
- controversy: name a comparable the viewer already distrusts.
- visual_break: return a SHOT DIRECTION (camera motion, close-up); the
  "opener" field is the shot description, not spoken text.
- question: a one-line question the viewer wants answered in 15 seconds.

PRODUCT CONTEXT
  Title: {product_title}
  What it does: {outcome}
  Primary pain: {pain}
  Target market: {market}

Return the JSON now. No code fences, no preamble."""


def _prompt_for(family: HookFamily, product: dict, market: str) -> str:
    return _SYSTEM_PROMPT.format(
        family=family,
        product_title=product.get("title", "(unnamed product)"),
        outcome=product.get("outcome", "(unspecified outcome)"),
        pain=product.get("pain", "(unspecified pain)"),
        market=market,
    )


def _deterministic_stub(family: HookFamily, product: dict) -> Hook:
    """Offline / dry-run / no-Groq fallback.

    Produces placeholder hooks that are STRUCTURALLY valid — downstream
    rendering won't choke on them — but obviously-placeholder enough that
    a reviewer will catch them if they slip past the kill-switch.
    """
    title = product.get("title", "this product")
    outcome = product.get("outcome", "the result")
    pain = product.get("pain", "the problem")
    stubs: dict[HookFamily, Hook] = {
        "pain_visible":   Hook(family, f"If {pain} ruins your day…",
                                f"Try this. 15-sec demo of {title}.",
                                "Yes it's actually this good — link in bio"),
        "outcome_tease":  Hook(family, f"Watched {title} deliver {outcome} in 11 seconds",
                                "The before/after is wild. Video shows the whole thing.",
                                "Yes it's actually this good — link in bio"),
        "curiosity_gap":  Hook(family, f"The reason pros use THIS instead of the usual",
                                f"They skip the regular approach and go straight to {title}.",
                                "Yes it works — link in bio"),
        "controversy":    Hook(family, f"Amazon is pissed this is $14 cheaper here",
                                "Same product, half the price. Here's how.",
                                "Yes it's real — link in bio"),
        "visual_break":   Hook(family, "[SHOT: extreme close-up, 1.5s, product in motion, no words]",
                                f"Then voiceover lands over cut to {outcome}.",
                                "Yes it's actually this good — link in bio"),
        "question":       Hook(family, "Why does nobody talk about this?",
                                f"15-sec answer: {outcome}. The video shows the demo.",
                                "Yes it works — link in bio"),
    }
    return stubs[family]


def _parse_hook(family: HookFamily, raw: str) -> Hook | None:
    """Parse the model's JSON response into a Hook. Returns None on garbage."""
    try:
        # Groq sometimes wraps in ```json blocks despite the instruction.
        cleaned = re.sub(r"^```(?:json)?|```$", "", raw.strip(), flags=re.MULTILINE).strip()
        data = json.loads(cleaned)
    except Exception as e:  # noqa: BLE001
        log.warning("hook_parse_fail family=%s err=%s", family, e)
        return None
    opener = (data.get("opener") or "").strip()
    voiceover = (data.get("voiceover") or "").strip()
    obj = (data.get("objection_handler") or "").strip()
    if not opener or not voiceover:
        return None
    return Hook(family=family, opener=opener, voiceover=voiceover,
                objection_handler=obj or "Yes it's actually this good — link in bio")


async def generate_six(product: dict, *, market: str = "US", dry_run: bool = False) -> list[Hook]:
    """Produce exactly six hooks for one product, one per family, in order.

    `product` must carry at least: title, outcome, pain. Extra keys are
    ignored. Any family whose LLM call fails or whose JSON is unparseable
    falls back to the deterministic stub for that family.
    """
    hooks: list[Hook] = []
    use_llm = not dry_run and not is_placeholder(get("GROQ_API_KEY"))
    if use_llm:
        # Lazy import so the module loads without shared.llm deps installed.
        from shared.llm import draft as llm_draft
    for family in HOOK_FAMILIES:
        if not use_llm:
            hooks.append(_deterministic_stub(family, product))
            continue
        prompt = _prompt_for(family, product, market)
        try:
            text = await llm_draft(prompt, "Return JSON now.",
                                   temperature=0.75, max_tokens=500)
            hook = _parse_hook(family, text)
        except Exception as e:  # noqa: BLE001
            log.warning("hook_llm_fail family=%s err=%s", family, e)
            hook = None
        hooks.append(hook or _deterministic_stub(family, product))
    return hooks


__all__ = ["HOOK_FAMILIES", "Hook", "HookFamily", "generate_six"]
