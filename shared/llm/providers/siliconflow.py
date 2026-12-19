"""SiliconFlow provider — OpenAI-compatible endpoint."""
from __future__ import annotations

import json
from typing import Type, TypeVar

from pydantic import BaseModel, ValidationError

from ...config import get
from .. import key_pool
from ..base import Provider, ProviderError
from ._openai_compat import chat_completion, extract_content

T = TypeVar("T", bound=BaseModel)


class SiliconFlowProvider(Provider):
    name = "siliconflow"
    base_url = "https://api.siliconflow.com/v1"

    # Free-tier allowlist (verified via docs.siliconflow.cn/en/userguide/models,
    # Dec 18 2026). Canonical IDs are case-sensitive on the API.
    ALLOWED_MODELS = frozenset({
        "Qwen/Qwen2.5-7B-Instruct",
        "Qwen/Qwen2-7B-Instruct",
        "deepseek-ai/DeepSeek-V2-Lite-Chat",
        "THUDM/glm-4-9b-chat",
    })
    DEFAULT_MODEL = "Qwen/Qwen2.5-7B-Instruct"

    def enabled(self) -> bool:
        return key_pool.enabled("siliconflow")

    def model_for(self, role: str) -> str:
        env_key = "SILICONFLOW_MODEL_DRAFT" if role == "draft" else "SILICONFLOW_MODEL_SCORE"
        model = get(env_key, self.DEFAULT_MODEL) or self.DEFAULT_MODEL
        if model not in self.ALLOWED_MODELS:
            raise ProviderError(
                f"siliconflow: model '{model}' is not in the free-tier allowlist "
                f"(set {env_key} to one of {sorted(self.ALLOWED_MODELS)})",
                retryable=False,
            )
        return model

    async def _call(self, system: str, user: str, role: str,
                    temperature: float, max_tokens: int, json_mode: bool) -> str:
        model = self.model_for(role)
        api_key, _env = key_pool.pick("siliconflow")
        try:
            data = await chat_completion(
                base_url=self.base_url,
                api_key=api_key,
                model=model,
                messages=[{"role": "system", "content": system},
                          {"role": "user", "content": user}],
                temperature=temperature,
                max_tokens=max_tokens,
                json_mode=json_mode,
            )
        except ProviderError as e:
            key_pool.penalize("siliconflow", api_key, status_code=e.status_code)
            raise
        text = extract_content(data)
        if not text:
            key_pool.penalize("siliconflow", api_key)
            raise ProviderError("siliconflow empty content", retryable=True)
        key_pool.reward("siliconflow", api_key)
        return text

    async def draft(self, system: str, user: str, *,
                    temperature: float = 0.7, max_tokens: int = 1600) -> str:
        return await self._call(system, user, "draft", temperature, max_tokens, json_mode=False)

    async def score_json(self, system: str, user: str, schema: Type[T], *,
                         temperature: float = 0.0, max_tokens: int = 1200) -> T:
        raw = await self._call(system, user, "score", temperature, max_tokens, json_mode=True)
        try:
            return schema.model_validate(json.loads(raw))
        except (json.JSONDecodeError, ValidationError) as e:
            raise ProviderError(f"siliconflow invalid JSON: {e}; raw={raw[:200]}", retryable=True)
