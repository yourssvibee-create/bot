"""Bot 8 LLM router: Groq (scoring/classification) → Gemini (profile vision)
→ OpenRouter (fallback for personalized DMs).

Isolated from other bots by reading BOT8_* keys explicitly, with fallbacks
to the shared pool.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot8.llm")


class LLMError(RuntimeError):
    pass


@dataclass
class Draft:
    text: str
    provider: str
    model: str


def _groq_key() -> str | None:
    k = get("GROQ_API_KEY")
    return None if is_placeholder(k) else k


def _gemini_key() -> str | None:
    k = get("BOT8_GEMINI_API_KEY") or get("GEMINI_API_KEY")
    return None if is_placeholder(k) else k


def _openrouter_key() -> str | None:
    k = get("BOT8_OPENROUTER_API_KEY") or get("OPENROUTER_API_KEY")
    return None if is_placeholder(k) else k


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def _call_groq(prompt: str, *, model: str = "llama-3.3-70b-versatile", json_mode: bool = False) -> str:
    key = _groq_key()
    if not key:
        raise LLMError("groq key missing")
    body: dict[str, Any] = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3,
    }
    if json_mode:
        body["response_format"] = {"type": "json_object"}
    r = httpx.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}"},
        json=body,
        timeout=30,
    )
    if r.status_code >= 500:
        raise LLMError(f"groq 5xx: {r.status_code}")
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


@retry(stop=stop_after_attempt(2), wait=wait_exponential(min=1, max=8))
def _call_openrouter(prompt: str, *, model: str = "anthropic/claude-3.5-sonnet") -> str:
    key = _openrouter_key()
    if not key:
        raise LLMError("openrouter key missing")
    r = httpx.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.7},
        timeout=45,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


# ─── public API ──────────────────────────────────────────────────────────
def draft(prompt: str, *, prefer: str = "groq", temperature: float = 0.7) -> Draft:
    """Short-form drafting (DMs, emails). Prefers Groq; falls back to OpenRouter."""
    order = ["groq", "openrouter"] if prefer == "groq" else ["openrouter", "groq"]
    last_err: Exception | None = None
    for p in order:
        try:
            if p == "groq":
                return Draft(_call_groq(prompt), "groq", "llama-3.3-70b-versatile")
            if p == "openrouter":
                return Draft(_call_openrouter(prompt), "openrouter", "anthropic/claude-3.5-sonnet")
        except Exception as e:  # noqa: BLE001
            log.warning("llm %s failed: %s", p, e)
            last_err = e
            continue
    raise LLMError(f"all providers failed: {last_err}")


def score_json(prompt: str) -> dict[str, Any]:
    """Structured scoring. Groq JSON mode only."""
    raw = _call_groq(prompt, json_mode=True)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise LLMError(f"groq returned non-json: {raw[:200]}") from e


def classify_reply(text: str) -> str:
    """Classify an incoming DM reply as yes / maybe / no / ignored.

    'ignored' is reserved for the scheduler when no reply arrives in-window;
    this function should return one of yes/maybe/no only.
    """
    if not text or not text.strip():
        return "ignored"
    prompt = (
        "Classify this reply to a cold DM proposing an affiliate partnership. "
        "Return JSON: {\"label\": \"yes|maybe|no\", \"reason\": \"...\"}.\n"
        "- yes: interested, wants details, agrees to join\n"
        "- maybe: curious but non-committal, asks for more info\n"
        "- no: declines, unsubscribe, 'stop', 'not interested'\n\n"
        f"Reply: {text!r}"
    )
    try:
        obj = score_json(prompt)
        label = str(obj.get("label", "")).strip().lower()
        return label if label in {"yes", "maybe", "no"} else "maybe"
    except LLMError as e:
        log.warning("classifier fallback to regex: %s", e)
        low = text.lower()
        if any(w in low for w in ("stop", "unsubscribe", "not interested", " no ", "no thanks")):
            return "no"
        if any(w in low for w in ("yes", "interested", "sign me up", "sure", "let's do it")):
            return "yes"
        return "maybe"
