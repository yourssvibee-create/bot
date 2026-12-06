"""OpenRouter provider — OpenAI-compatible at openrouter.ai/api/v1."""
from __future__ import annotations

from typing import Type, TypeVar

from pydantic import BaseModel

from ...config import get
from .. import key_pool
from ..base import Provider, ProviderError
from ._openai_compat import chat_completion, extract_content, validate_json

T = TypeVar("T", bound=BaseModel)


class OpenRouterProvider(Provider):
    name = "openrouter"
    base_url = "https://openrouter.ai/api/v1"

    def enabled(self) -> bool:
        return key_pool.enabled("openrouter")

    def model_for(self, role: str) -> str:
        if role == "draft":
            return get("OPENROUTER_MODEL_DRAFT",
                      "baidu/ernie-5.5-flash-preview:free")  # type: ignore[return-value]
        return get("OPENROUTER_MODEL_SCORE",
                  "baidu/ernie-5.5-flash-preview:free")  # type: ignore[return-value]

    def _headers(self) -> dict[str, str]:
        return {
            "HTTP-Referer": get("OPENROUTER_REFERER", "https://ominvo.com") or "https://ominvo.com",
            "X-Title": get("OPENROUTER_TITLE", "Ominvo Bot 1") or "Ominvo Bot 1",
        }

    async def draft(self, system: str, user: str, *,
                    temperature: float = 0.7, max_tokens: int = 1600) -> str:
        api_key, _env = key_pool.pick("openrouter")
        try:
            data = await chat_completion(
                base_url=self.base_url,
                api_key=api_key,
                model=self.model_for("draft"),
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=max_tokens,
                extra_headers=self._headers(),
            )
        except ProviderError as e:
            key_pool.penalize("openrouter", api_key, status_code=e.status_code)
            raise
        text = extract_content(data)
        if not text:
            key_pool.penalize("openrouter", api_key)
            raise ProviderError("empty draft content", retryable=True)
        key_pool.reward("openrouter", api_key)
        return text

    async def score_json(self, system: str, user: str, schema: Type[T], *,
                         temperature: float = 0.0, max_tokens: int = 1200) -> T:
        api_key, _env = key_pool.pick("openrouter")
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
                extra_headers=self._headers(),
            )
        except ProviderError as e:
            key_pool.penalize("openrouter", api_key, status_code=e.status_code)
            raise
        try:
            out = validate_json(extract_content(data), schema)
        except ProviderError:
            key_pool.penalize("openrouter", api_key)
            raise
        key_pool.reward("openrouter", api_key)
        return out
