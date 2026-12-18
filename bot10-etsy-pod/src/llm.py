"""Thin facade over shared.llm.pool for bot10 prompts.

Historically used shared.llm.router.chat directly (bypassing the 8-worker
budget gate). Now routes through shared.llm.pool.call() so caps, worker
spec-fit and persistent-asking escalation all apply.

Each helper returns the string result (legacy public signature) AND, via
`*_with_id`, also exposes the llm_usage.id so downstream processors can
call shared.llm.pool_db.mark_output_consumed(id) when they actually use
the output. This powers Worker 4 (used_rate) and Worker 7 (quality).
"""
from __future__ import annotations

from dataclasses import dataclass

from shared.llm import (
    LLMCappedError,
    LLMHardCappedError,
    LLMResponse,
    LLMWasteRejectedError,
    call as llm_call,
)
from shared.logging import get_logger

log = get_logger("bot10.llm")

BOT_ID = "bot10"


class LLMError(RuntimeError):
    pass


@dataclass
class _Out:
    text: str
    usage_id: int | None


def _call(task: str, system: str, user: str, *,
          max_tokens: int, temperature: float = 0.7) -> _Out:
    """Core call wrapper. `system` is prepended to `user` because pool.call
    takes a single prompt — the router's system/user split happens
    internally when the pool invokes the router."""
    prompt = f"{system}\n\n{user}" if system else user
    try:
        resp: LLMResponse = llm_call(
            bot_id=BOT_ID, task=task, prompt=prompt,
            max_tokens=max_tokens, temperature=temperature,
        )
    except (LLMCappedError, LLMHardCappedError, LLMWasteRejectedError) as e:
        log.warning("bot10 llm gated (%s): %s", task, e)
        raise LLMError(str(e)) from e
    except Exception as e:  # noqa: BLE001
        log.warning("bot10 llm failed (%s): %s", task, e)
        raise LLMError(str(e)) from e
    return _Out(text=resp.text, usage_id=resp.usage_id)


# ─── per-task helpers ───────────────────────────────────────────────────

def flux_prompt(niche: str, angle: str, concept_hint: str = "") -> str:
    system = (
        "You write Flux image-generation prompts for Etsy POD designs. "
        "Output ONE line, under 280 chars, print-ready, brand-safe (no logos, "
        "no real company names, no celebrity likenesses). No quotes, no preface."
    )
    user = (
        f"Niche: {niche}\nAngle: {angle}\n"
        f"Concept hint: {concept_hint or 'auto'}\n\n"
        "Write the Flux prompt."
    )
    return _call("flux_prompt", system, user, max_tokens=200).text.strip()


def flux_prompt_with_id(niche: str, angle: str, concept_hint: str = "") -> _Out:
    system = (
        "You write Flux image-generation prompts for Etsy POD designs. "
        "Output ONE line, under 280 chars, print-ready, brand-safe (no logos, "
        "no real company names, no celebrity likenesses). No quotes, no preface."
    )
    user = (
        f"Niche: {niche}\nAngle: {angle}\n"
        f"Concept hint: {concept_hint or 'auto'}\n\n"
        "Write the Flux prompt."
    )
    out = _call("flux_prompt", system, user, max_tokens=200)
    return _Out(text=out.text.strip(), usage_id=out.usage_id)


def listing_title(niche: str, concept: str, keywords: list[str]) -> str:
    system = (
        "You write Etsy SEO titles. 120–140 chars, front-load keywords, no "
        "trademark terms, no emoji, use natural phrasing. Output title only."
    )
    user = f"Niche: {niche}\nConcept: {concept}\nKeywords: {', '.join(keywords[:10])}"
    return _call("listing_title", system, user, max_tokens=120).text.strip().strip('"')


def listing_tags(niche: str, concept: str, keywords: list[str]) -> list[str]:
    system = (
        "Output exactly 13 Etsy tags, comma-separated, max 20 chars each, "
        "lowercase, no punctuation beyond spaces. No trademark terms."
    )
    user = f"Niche: {niche}\nConcept: {concept}\nSeeds: {', '.join(keywords[:15])}"
    raw = _call("listing_tags", system, user, max_tokens=180).text
    tags = [t.strip().lower() for t in raw.split(",") if t.strip()]
    return tags[:13]


def listing_description(niche: str, concept: str, product_types: list[str]) -> str:
    system = (
        "Write Etsy product descriptions in 3 sections: (1) hook paragraph, "
        "(2) bulleted features & gift ideas, (3) care + shipping blurb. "
        "Friendly, not pushy. 200–300 words. Plain text, no markdown."
    )
    user = f"Niche: {niche}\nConcept: {concept}\nProducts: {', '.join(product_types)}"
    return _call("listing_description", system, user, max_tokens=600).text.strip()


def listing_description_with_id(niche: str, concept: str, product_types: list[str]) -> _Out:
    system = (
        "Write Etsy product descriptions in 3 sections: (1) hook paragraph, "
        "(2) bulleted features & gift ideas, (3) care + shipping blurb. "
        "Friendly, not pushy. 200–300 words. Plain text, no markdown."
    )
    user = f"Niche: {niche}\nConcept: {concept}\nProducts: {', '.join(product_types)}"
    out = _call("listing_description", system, user, max_tokens=600)
    return _Out(text=out.text.strip(), usage_id=out.usage_id)


def social_copy(channel: str, niche: str, concept: str, listing_url: str) -> str:
    system_by_channel = {
        "pinterest": "Pin description, 2–3 sentences, keyword-rich, end with CTA 'Shop now'.",
        "instagram": "IG caption, hook line + 2 short paras + 20 niche hashtags grouped at end.",
        "tiktok":    "TikTok caption, 1 line + 5 hashtags, casual.",
        "twitter":   "X post, single line under 240 chars, no hashtags.",
        "facebook":  "FB page post, 2 short paragraphs, warm tone.",
    }
    system = system_by_channel.get(channel, system_by_channel["instagram"])
    user = f"Niche: {niche}\nConcept: {concept}\nListing: {listing_url}"
    return _call(f"social_copy_{channel}", system, user, max_tokens=400).text.strip()


def social_copy_with_id(channel: str, niche: str, concept: str, listing_url: str) -> _Out:
    system_by_channel = {
        "pinterest": "Pin description, 2–3 sentences, keyword-rich, end with CTA 'Shop now'.",
        "instagram": "IG caption, hook line + 2 short paras + 20 niche hashtags grouped at end.",
        "tiktok":    "TikTok caption, 1 line + 5 hashtags, casual.",
        "twitter":   "X post, single line under 240 chars, no hashtags.",
        "facebook":  "FB page post, 2 short paragraphs, warm tone.",
    }
    system = system_by_channel.get(channel, system_by_channel["instagram"])
    user = f"Niche: {niche}\nConcept: {concept}\nListing: {listing_url}"
    out = _call(f"social_copy_{channel}", system, user, max_tokens=400)
    return _Out(text=out.text.strip(), usage_id=out.usage_id)


def score_concept(niche: str, concept: str, demand: int, saturation: int) -> int:
    """Composite 0..100 score. Heuristic — no LLM call (kept for API parity)."""
    base = max(0, min(100, demand - saturation + 50))
    return base
