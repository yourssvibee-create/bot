"""xAI Grok provider — OpenAI-compatible at api.x.ai/v1.

Grok 4 / grok-4-mini are the current public models. The xAI endpoint
accepts the same schema as OpenAI's /chat/completions, so the
_openai_compat helpers work unchanged.
"""
from __future__ import annotations

from typing import Type, TypeVar

from pydantic import BaseModel

from ...config import get
from .. import key_pool
from ..base import Provider, ProviderError
from ._openai_compat import chat_completion, extract_content, validate_json

T = TypeVar("T", bound=BaseModel)


class GrokProvider(Provider):
    name = "grok"
    base_url = "https://api.x.ai/v1"

    def enabled(self) -> bool:
        return key_pool.enabled("grok")

    def model_for(self, role: str) -> str:
        if role == "draft":
            return get("GROK_MODEL_DRAFT", "grok-4")  # type: ignore[return-value]
        return get("GROK_MODEL_SCORE", "grok-4-mini")  # type: ignore[return-value]

    async def draft(self, system: str, user: str, *,
                    temperature: float = 0.7, max_tokens: int = 1600) -> str:
        api_key, _env = key_pool.pick("grok")
        try:
            data = await chat_completion(
                base_url=self.base_url,
                api_key=api_key,
                model=self.model_for("draft"),
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=max_tokens,
            )
        except ProviderError as e:
            key_pool.penalize("grok", api_key, status_code=e.status_code)
            raise
        text = extract_content(data)
        if not text:
            key_pool.penalize("grok", api_key)
            raise ProviderError("empty draft content", retryable=True)
        key_pool.reward("grok", api_key)
        return text

    async def score_json(self, system: str, user: str, schema: Type[T], *,
                         temperature: float = 0.0, max_tokens: int = 1200) -> T:
        api_key, _env = key_pool.pick("grok")
        try:
            data = await chat_completion(
                base_url=self.base_url,
                api_key=api_key,
                model=self.model_for("score"),
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=max_tokens,
                json_mode=True,
            )
        except ProviderError as e:
            key_pool.penalize("grok", api_key, status_code=e.status_code)
            raise
        try:
            out = validate_json(extract_content(data), schema)
        except ProviderError:
            key_pool.penalize("grok", api_key)
            raise
        key_pool.reward("grok", api_key)
        return out
