"""Hugging Face Inference API provider (chat_completions endpoint)."""
from __future__ import annotations

import json
import os
from typing import Type, TypeVar

from pydantic import BaseModel, ValidationError

from ...config import get
from .. import key_pool
from ..base import Provider, ProviderError
from ._openai_compat import chat_completion, extract_content

T = TypeVar("T", bound=BaseModel)


class HuggingFaceProvider(Provider):
    name = "huggingface"
    # HF Inference Routers expose OpenAI-compatible /v1/chat/completions.
    # (api-inference.huggingface.co is deprecated; router.huggingface.co is live.)
    base_url = "https://router.huggingface.co/v1"

    def enabled(self) -> bool:
        # Disabled for chat routing Dec 18: all 8 HF accounts exhausted their
        # one-time free credits on Inference Providers (HTTP 402). HF image
        # generation (shared/media/image_pool.py) is a separate path and still
        # uses these keys. Set HUGGINGFACE_CHAT_ENABLED=1 to re-enable chat
        # (e.g. after subscribing to PRO or topping up credits).
        if os.environ.get("HUGGINGFACE_CHAT_ENABLED", "0") != "1":
            return False
        return key_pool.enabled("huggingface")

    def model_for(self, role: str) -> str:
        if role == "draft":
            return get("HUGGINGFACE_MODEL_DRAFT", "meta-llama/Llama-3.1-8B-Instruct") or "meta-llama/Llama-3.1-8B-Instruct"
        return get("HUGGINGFACE_MODEL_SCORE", "meta-llama/Llama-3.1-8B-Instruct") or "meta-llama/Llama-3.1-8B-Instruct"

    async def _call(self, system: str, user: str, role: str,
                    temperature: float, max_tokens: int, json_mode: bool) -> str:
        model = self.model_for(role)
        api_key, _env = key_pool.pick("huggingface")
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
            key_pool.penalize("huggingface", api_key, status_code=e.status_code)
            raise
        text = extract_content(data)
        if not text:
            key_pool.penalize("huggingface", api_key)
            raise ProviderError("huggingface empty content", retryable=True)
        key_pool.reward("huggingface", api_key)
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
            raise ProviderError(f"huggingface invalid JSON: {e}; raw={raw[:200]}", retryable=True)
