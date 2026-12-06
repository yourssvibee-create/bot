"""Cohere provider — uses v2 /chat endpoint."""
from __future__ import annotations

import json
from typing import Type, TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from ...config import get
from .. import key_pool
from ..base import Provider, ProviderError

T = TypeVar("T", bound=BaseModel)


class CohereProvider(Provider):
    name = "cohere"
    base_url = "https://api.cohere.com/v2"

    def enabled(self) -> bool:
        return key_pool.enabled("cohere")

    def model_for(self, role: str) -> str:
        if role == "draft":
            return get("COHERE_MODEL_DRAFT", "command-r-08-2024") or "command-r-08-2024"
        return get("COHERE_MODEL_SCORE", "command-r-08-2024") or "command-r-08-2024"

    async def _chat(self, system: str, user: str, model: str,
                    temperature: float, max_tokens: int, json_mode: bool) -> str:
        api_key, _env = key_pool.pick("cohere")
        url = f"{self.base_url}/chat"
        payload = {
            "model": model,
            "messages": [{"role": "system", "content": system},
                         {"role": "user", "content": user}],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 429:
                key_pool.penalize("cohere", api_key, status_code=429)
                raise ProviderError("cohere 429", retryable=True, status_code=429)
            if resp.status_code >= 400:
                key_pool.penalize("cohere", api_key, status_code=resp.status_code)
                raise ProviderError(f"cohere {resp.status_code}: {resp.text[:300]}",
                                    retryable=resp.status_code >= 500 or resp.status_code == 429,
                                    status_code=resp.status_code)
        except httpx.HTTPError as e:
            key_pool.penalize("cohere", api_key)
            raise ProviderError(f"cohere http: {e}", retryable=True)
        data = resp.json()
        content_blocks = (data.get("message") or {}).get("content") or []
        text = "".join(b.get("text", "") for b in content_blocks).strip()
        if not text:
            key_pool.penalize("cohere", api_key)
            raise ProviderError("cohere empty content", retryable=True)
        key_pool.reward("cohere", api_key)
        return text

    async def draft(self, system: str, user: str, *,
                    temperature: float = 0.7, max_tokens: int = 1600) -> str:
        return await self._chat(system, user, self.model_for("draft"),
                                temperature, max_tokens, json_mode=False)

    async def score_json(self, system: str, user: str, schema: Type[T], *,
                         temperature: float = 0.0, max_tokens: int = 1200) -> T:
        raw = await self._chat(system, user, self.model_for("score"),
                               temperature, max_tokens, json_mode=True)
        try:
            return schema.model_validate(json.loads(raw))
        except (json.JSONDecodeError, ValidationError) as e:
            raise ProviderError(f"cohere invalid JSON: {e}; raw={raw[:200]}", retryable=True)
