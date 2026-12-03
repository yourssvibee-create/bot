"""Groq provider — OpenAI-compatible endpoint with reasoning_effort for gpt-oss."""
from __future__ import annotations

from typing import Type, TypeVar

from pydantic import BaseModel

from ...config import get, is_placeholder
from .. import key_pool
from ..base import Provider, ProviderError
from ._openai_compat import chat_completion, extract_content, validate_json

T = TypeVar("T", bound=BaseModel)


class GroqProvider(Provider):
    name = "groq"
    base_url = "https://api.groq.com/openai/v1"

    def enabled(self) -> bool:
        return key_pool.enabled("groq")

    def model_for(self, role: str) -> str:
        if role == "draft":
            return get("GROQ_MODEL_DRAFT", "openai/gpt-oss-120b")  # type: ignore[return-value]
        return get("GROQ_MODEL_SCORE", "openai/gpt-oss-20b")  # type: ignore[return-value]

    def _reasoning_kwargs(self, model: str) -> dict:
        # gpt-oss-* on Groq is a reasoning model — without reasoning_effort=low
        # every token is burned on the chain-of-thought and `content` is empty.
        if model.startswith("openai/gpt-oss"):
            return {"reasoning_effort": "low"}
        return {}

    async def draft(self, system: str, user: str, *,
                    temperature: float = 0.7, max_tokens: int = 1600) -> str:
        model = self.model_for("draft")
        api_key, _env = key_pool.pick("groq")
        try:
            data = await chat_completion(
                base_url=self.base_url,
                api_key=api_key,
                model=model,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=max_tokens,
                extra_body=self._reasoning_kwargs(model),
            )
        except ProviderError as e:
            key_pool.penalize("groq", api_key, status_code=e.status_code)
            raise
        text = extract_content(data)
        if not text:
            key_pool.penalize("groq", api_key)
            raise ProviderError("empty draft content", retryable=True)
        key_pool.reward("groq", api_key)
        return text

    async def score_json(self, system: str, user: str, schema: Type[T], *,
                         temperature: float = 0.0, max_tokens: int = 1200) -> T:
        model = self.model_for("score")
        api_key, _env = key_pool.pick("groq")
        try:
            data = await chat_completion(
                base_url=self.base_url,
                api_key=api_key,
                model=model,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=max_tokens,
                json_mode=True,
                extra_body=self._reasoning_kwargs(model),
            )
        except ProviderError as e:
            key_pool.penalize("groq", api_key, status_code=e.status_code)
            raise
        try:
            out = validate_json(extract_content(data), schema)
        except ProviderError:
            key_pool.penalize("groq", api_key)
            raise
        key_pool.reward("groq", api_key)
        return out
