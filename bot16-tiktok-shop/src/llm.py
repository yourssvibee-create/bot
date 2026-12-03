"""Bot 16 LLM router — thin wrapper around Groq / OpenRouter.

Score path uses JSON mode; script generation uses plain completion.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot16.llm")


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


def _openrouter_key() -> str | None:
    k = get("BOT16_OPENROUTER_API_KEY") or get("OPENROUTER_API_KEY")
    return None if is_placeholder(k) else k


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=10))
def _call_groq(prompt: str, *, model: str = "llama-3.3-70b-versatile", json_mode: bool = False) -> str:
    key = _groq_key()
    if not key:
        raise LLMError("groq key missing")
    body: dict[str, Any] = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.3 if json_mode else 0.8,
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
        json={"model": model, "messages": [{"role": "user", "content": prompt}], "temperature": 0.8},
        timeout=45,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


def draft(prompt: str, *, prefer: str = "groq") -> Draft:
    order = ["groq", "openrouter"] if prefer == "groq" else ["openrouter", "groq"]
    last: Exception | None = None
    for p in order:
        try:
            if p == "groq":
                return Draft(_call_groq(prompt), "groq", "llama-3.3-70b-versatile")
            return Draft(_call_openrouter(prompt), "openrouter", "anthropic/claude-3.5-sonnet")
        except Exception as e:  # noqa: BLE001
            log.warning("llm %s failed: %s", p, e)
            last = e
    raise LLMError(f"all providers failed: {last}")


def score_json(prompt: str) -> dict[str, Any]:
    raw = _call_groq(prompt, json_mode=True)
    try:
        return json.loads(raw)
    except json.JSONDecodeError as e:
        raise LLMError(f"groq returned non-json: {raw[:200]}") from e
