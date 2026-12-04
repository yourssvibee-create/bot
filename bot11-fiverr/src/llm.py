"""Bot 14 LLM router: Groq (drafts) -> Gemini (vision/analysis) -> OpenRouter (fallback).

Isolated from Bot 2's keys by reading BOT11_GEMINI_API_KEY and
BOT11_OPENROUTER_API_KEY explicitly. Groq is the shared GROQ_API_KEY.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Optional

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot11.llm")


class LLMError(RuntimeError):
    pass


@dataclass
class Draft:
    text: str
    provider: str
    model: str


# ─── Groq ─────────────────────────────────────────────────────────────────

GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
GROQ_DEFAULT = "llama-3.3-70b-versatile"
GROQ_FAST = "llama-3.1-8b-instant"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1.5, min=1, max=6))
def _groq(prompt: str, *, system: Optional[str] = None, model: str = GROQ_DEFAULT, max_tokens: int = 1200) -> str:
    key = get("GROQ_API_KEY", required=True)
    msgs: list[dict[str, Any]] = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": prompt})
    r = httpx.post(
        GROQ_URL,
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model, "messages": msgs, "max_tokens": max_tokens, "temperature": 0.6},
        timeout=45,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


# ─── Gemini ───────────────────────────────────────────────────────────────

GEMINI_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
GEMINI_DEFAULT = "gemini-2.0-flash"
GEMINI_VISION = "gemini-2.5-flash"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1.5, min=1, max=6))
def _gemini(prompt: str, *, system: Optional[str] = None, model: str = GEMINI_DEFAULT, images: Optional[list[bytes]] = None) -> str:
    key = get("BOT11_GEMINI_API_KEY")
    if not key or is_placeholder(key):
        raise LLMError("gemini: BOT11_GEMINI_API_KEY not set")
    parts: list[dict[str, Any]] = []
    if system:
        parts.append({"text": f"{system}\n\n"})
    parts.append({"text": prompt})
    for img in images or []:
        import base64 as _b64
        parts.append({"inline_data": {"mime_type": "image/png", "data": _b64.b64encode(img).decode("ascii")}})
    r = httpx.post(
        GEMINI_URL_TEMPLATE.format(model=model),
        params={"key": key},
        json={"contents": [{"parts": parts}], "generationConfig": {"temperature": 0.6, "maxOutputTokens": 1200}},
        timeout=45,
    )
    r.raise_for_status()
    cand = r.json().get("candidates") or []
    if not cand:
        raise LLMError("gemini: empty candidates")
    return cand[0]["content"]["parts"][0]["text"]


# ─── OpenRouter ───────────────────────────────────────────────────────────

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OPENROUTER_DEFAULT = "meta-llama/llama-3.3-70b-instruct:free"


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1.5, min=1, max=6))
def _openrouter(prompt: str, *, system: Optional[str] = None, model: str = OPENROUTER_DEFAULT) -> str:
    key = get("BOT11_OPENROUTER_API_KEY")
    if not key or is_placeholder(key):
        raise LLMError("openrouter: BOT11_OPENROUTER_API_KEY not set")
    msgs: list[dict[str, Any]] = []
    if system:
        msgs.append({"role": "system", "content": system})
    msgs.append({"role": "user", "content": prompt})
    r = httpx.post(
        OPENROUTER_URL,
        headers={"Authorization": f"Bearer {key}"},
        json={"model": model, "messages": msgs, "max_tokens": 1200, "temperature": 0.6},
        timeout=45,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"]


# ─── Public API ───────────────────────────────────────────────────────────

def draft(prompt: str, *, system: Optional[str] = None, prefer: str = "groq") -> Draft:
    """Default route: Groq -> Gemini -> OpenRouter. Pass prefer='gemini' or
    'openrouter' to start the chain elsewhere (used by vision calls)."""
    order = {"groq": ["groq", "gemini", "openrouter"],
             "gemini": ["gemini", "groq", "openrouter"],
             "openrouter": ["openrouter", "groq", "gemini"]}.get(prefer, ["groq", "gemini", "openrouter"])
    last: Optional[BaseException] = None
    for provider in order:
        try:
            if provider == "groq":
                return Draft(text=_groq(prompt, system=system), provider="groq", model=GROQ_DEFAULT)
            if provider == "gemini":
                return Draft(text=_gemini(prompt, system=system), provider="gemini", model=GEMINI_DEFAULT)
            if provider == "openrouter":
                return Draft(text=_openrouter(prompt, system=system), provider="openrouter", model=OPENROUTER_DEFAULT)
        except Exception as e:
            log.warning("llm.%s.failed err=%s", provider, e)
            last = e
    raise LLMError(f"all providers failed; last={last!r}")


def vision(prompt: str, images: list[bytes], *, system: Optional[str] = None) -> Draft:
    """Vision calls go Gemini-first; no Groq vision model wired yet."""
    try:
        return Draft(text=_gemini(prompt, system=system, model=GEMINI_VISION, images=images), provider="gemini", model=GEMINI_VISION)
    except Exception as e:
        log.warning("llm.vision.gemini_failed err=%s", e)
        # OpenRouter has vision-capable models too; cheap retry.
        return Draft(
            text=_openrouter(f"[vision context: {len(images)} image(s) attached]\n\n{prompt}", system=system),
            provider="openrouter",
            model=OPENROUTER_DEFAULT,
        )
