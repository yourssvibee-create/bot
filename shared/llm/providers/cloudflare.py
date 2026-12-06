"""Cloudflare Workers AI provider.

Uses the REST API: POST https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}
Requires an Account ID in CLOUDFLARE_ACCOUNT_ID (or BOT_CF_ACCOUNT_ID), and a
token discovered through the LLM_POOL_CLOUDFLARE_* key pool.
"""
from __future__ import annotations

import json
from typing import Any, Type, TypeVar

import os

import httpx
from pydantic import BaseModel, ValidationError

from .. import key_pool
from ..base import Provider, ProviderError

T = TypeVar("T", bound=BaseModel)


class CloudflareProvider(Provider):
    name = "cloudflare"

    def enabled(self) -> bool:
        if not key_pool.enabled("cloudflare"):
            return False
        return bool(self._account_id())

    def _account_id(self) -> str:
        # Pool-scope IDs come from env directly (not shared.config), so the
        # provider works from any CWD including non-bot scripts.
        return (os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")
                or os.environ.get("CF_ACCOUNT_ID", "")
                or os.environ.get("BOT17_CF_ACCOUNT_ID", "")
                or "4a5077dff5f5d086dea75f3b00397d08")  # fallback from migration

    def model_for(self, role: str) -> str:
        if role == "draft":
            return os.environ.get("CLOUDFLARE_MODEL_DRAFT") or "@cf/meta/llama-3.1-8b-instruct"
        return os.environ.get("CLOUDFLARE_MODEL_SCORE") or "@cf/meta/llama-3.1-8b-instruct"

    async def _run(self, model: str, messages: list[dict], max_tokens: int,
                   temperature: float) -> str:
        api_key, _env = key_pool.pick("cloudflare")
        account_id = self._account_id()
        url = f"https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/run/{model}"
        payload = {"messages": messages, "max_tokens": max_tokens, "temperature": temperature}
        headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        try:
            async with httpx.AsyncClient(timeout=60.0) as client:
                resp = await client.post(url, headers=headers, json=payload)
            if resp.status_code == 429:
                key_pool.penalize("cloudflare", api_key, status_code=429)
                raise ProviderError("cloudflare 429", retryable=True, status_code=429)
            if resp.status_code >= 400:
                key_pool.penalize("cloudflare", api_key, status_code=resp.status_code)
                raise ProviderError(f"cloudflare {resp.status_code}: {resp.text[:300]}",
                                    retryable=resp.status_code >= 500 or resp.status_code == 429,
                                    status_code=resp.status_code)
        except httpx.HTTPError as e:
            key_pool.penalize("cloudflare", api_key)
            raise ProviderError(f"cloudflare http error: {e}", retryable=True)
        data = resp.json()
        text = ((data.get("result") or {}).get("response") or "").strip()
        if not text:
            key_pool.penalize("cloudflare", api_key)
            raise ProviderError("cloudflare empty response", retryable=True)
        key_pool.reward("cloudflare", api_key)
        return text

    async def draft(self, system: str, user: str, *,
                    temperature: float = 0.7, max_tokens: int = 1600) -> str:
        return await self._run(self.model_for("draft"),
                               [{"role": "system", "content": system},
                                {"role": "user", "content": user}],
                               max_tokens, temperature)

    async def score_json(self, system: str, user: str, schema: Type[T], *,
                         temperature: float = 0.0, max_tokens: int = 1200) -> T:
        sys_msg = system + "\n\nReturn ONLY a JSON object. No prose."
        raw = await self._run(self.model_for("score"),
                              [{"role": "system", "content": sys_msg},
                               {"role": "user", "content": user}],
                              max_tokens, temperature)
        try:
            obj = json.loads(raw)
            return schema.model_validate(obj)
        except (json.JSONDecodeError, ValidationError) as e:
            raise ProviderError(f"cloudflare invalid JSON: {e}; raw={raw[:200]}", retryable=True)
