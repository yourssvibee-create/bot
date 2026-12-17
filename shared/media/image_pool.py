"""Pooled free image generator.

Rotates across providers, all free:
    1. huggingface (FLUX.1-dev / FLUX.1-schnell) — 8+ keys
    2. cloudflare  (@cf/black-forest-labs/flux-1-schnell) — 6+ keys
    3. pollinations (no key, soft rate limit) — last-resort fallback

Each provider pulls its key via `shared.llm.key_pool.pick()` so a 429
cools the key and the next call rotates. Returns raw PNG bytes.

Public surface:

    generate_image(prompt, *, width=1024, height=1024,
                   negative_prompt="", seed=None,
                   providers=None) -> bytes

`providers` is an ordered list of provider slugs to try. Default order
is ("huggingface", "cloudflare", "pollinations"). Each provider is
tried until one succeeds or every key is cooling.
"""
from __future__ import annotations

import base64
import os
import random
import urllib.parse
from dataclasses import dataclass
from typing import Callable

import httpx

from ..llm import key_pool
from ..logging import get_logger

log = get_logger("media.image_pool")


class ImageError(RuntimeError):
    pass


# ── provider calls ──────────────────────────────────────────────────────────

_HF_MODEL = os.environ.get("IMAGE_HF_MODEL", "black-forest-labs/FLUX.1-dev")
_HF_BASE = "https://api-inference.huggingface.co/models"

_CF_MODEL = os.environ.get("IMAGE_CF_MODEL", "@cf/black-forest-labs/flux-1-schnell")
_CF_ACCOUNT = os.environ.get("CLOUDFLARE_ACCOUNT_ID", "")

_POLLINATIONS_BASE = "https://image.pollinations.ai/prompt"


def _hf_call(prompt: str, negative: str, w: int, h: int, seed: int,
             token: str, timeout: float) -> bytes:
    url = f"{_HF_BASE}/{_HF_MODEL}"
    payload = {
        "inputs": prompt,
        "parameters": {
            "negative_prompt": negative,
            "width": w,
            "height": h,
            "num_inference_steps": 28,
            "guidance_scale": 3.5,
            "seed": seed,
        },
        "options": {"wait_for_model": True},
    }
    with httpx.Client(timeout=timeout) as c:
        r = c.post(url, headers={"Authorization": f"Bearer {token}"}, json=payload)
        if r.status_code in (429, 503):
            raise _RateLimited(r.status_code)
        if r.status_code in (401, 403):
            raise _KeyDead(r.status_code)
        r.raise_for_status()
        ctype = r.headers.get("content-type", "")
        if "image/" in ctype:
            return r.content
        body = r.json()
        if isinstance(body, list) and body and "generated_image" in body[0]:
            return base64.b64decode(body[0]["generated_image"])
        raise ImageError(f"unexpected_hf_response: {str(body)[:200]}")


def _cf_call(prompt: str, negative: str, w: int, h: int, seed: int,
             token: str, timeout: float) -> bytes:
    if not _CF_ACCOUNT:
        raise ImageError("CLOUDFLARE_ACCOUNT_ID not set — skip cloudflare")
    url = (f"https://api.cloudflare.com/client/v4/accounts/"
           f"{_CF_ACCOUNT}/ai/run/{_CF_MODEL}")
    # CF's flux-schnell accepts width/height up to 2048 and 4-8 steps.
    payload = {
        "prompt": prompt,
        "num_steps": 8,
        "width": min(w, 2048),
        "height": min(h, 2048),
        "seed": seed,
    }
    with httpx.Client(timeout=timeout) as c:
        r = c.post(url, headers={"Authorization": f"Bearer {token}"}, json=payload)
        if r.status_code == 429:
            raise _RateLimited(429)
        if r.status_code in (401, 403):
            raise _KeyDead(r.status_code)
        r.raise_for_status()
        body = r.json()
        # CF returns {"result": {"image": "<base64>"}, "success": true, ...}
        if not body.get("success"):
            raise ImageError(f"cf_error: {str(body.get('errors'))[:200]}")
        img_b64 = body.get("result", {}).get("image")
        if not img_b64:
            raise ImageError(f"cf_no_image: {str(body)[:200]}")
        return base64.b64decode(img_b64)


def _pollinations_call(prompt: str, negative: str, w: int, h: int, seed: int,
                       token: str, timeout: float) -> bytes:
    # No key — token arg is ignored. Model param forces FLUX.
    q = urllib.parse.quote(prompt[:1800])
    url = (f"{_POLLINATIONS_BASE}/{q}"
           f"?width={w}&height={h}&seed={seed}&model=flux&nologo=true")
    with httpx.Client(timeout=timeout, follow_redirects=True) as c:
        r = c.get(url)
        if r.status_code == 429:
            raise _RateLimited(429)
        r.raise_for_status()
        if not r.content or len(r.content) < 1024:
            raise ImageError(f"pollinations_short_body: {len(r.content)} bytes")
        return r.content


class _RateLimited(Exception):
    def __init__(self, code: int):
        self.code = code


class _KeyDead(Exception):
    def __init__(self, code: int):
        self.code = code


@dataclass
class _Provider:
    slug: str
    needs_key: bool
    call: Callable[..., bytes]


_PROVIDERS: dict[str, _Provider] = {
    "huggingface": _Provider("huggingface", True, _hf_call),
    "cloudflare":  _Provider("cloudflare",  True, _cf_call),
    "pollinations": _Provider("pollinations", False, _pollinations_call),
}

_DEFAULT_ORDER = ("huggingface", "cloudflare", "pollinations")


# ── public ──────────────────────────────────────────────────────────────────


def generate_image(prompt: str, *,
                   width: int = 1024,
                   height: int = 1024,
                   negative_prompt: str = "",
                   seed: int | None = None,
                   providers: tuple[str, ...] | list[str] | None = None,
                   timeout: float = 180.0,
                   max_attempts_per_provider: int = 3) -> bytes:
    """Generate one image. Returns raw PNG/JPEG bytes.

    Walks the provider list; each provider rotates through its pooled
    keys. A 429 cools the current key and the next attempt picks a
    fresh one. When a provider has no usable keys, we move on.
    """
    if seed is None:
        seed = random.randint(1, 2**31 - 1)
    order = tuple(providers) if providers else _DEFAULT_ORDER
    last_err: str | None = None

    for slug in order:
        prov = _PROVIDERS.get(slug)
        if prov is None:
            log.warning("image.unknown_provider", extra={"provider": slug})
            continue

        attempts = 0
        while attempts < max_attempts_per_provider:
            attempts += 1
            # Grab a key (or placeholder "" for keyless providers).
            token = ""
            env_name = "-"
            if prov.needs_key:
                try:
                    token, env_name = key_pool.pick(slug)
                except RuntimeError as e:
                    log.info("image.provider_exhausted",
                             extra={"provider": slug, "err": str(e)})
                    break  # provider has no usable keys — next provider

            try:
                png = prov.call(prompt, negative_prompt, width, height, seed,
                                token, timeout)
                if prov.needs_key:
                    key_pool.reward(slug, token)
                log.info("image.ok",
                         extra={"provider": slug, "env": env_name,
                                "bytes": len(png), "w": width, "h": height})
                return png
            except _RateLimited as e:
                if prov.needs_key:
                    key_pool.penalize(slug, token, status_code=e.code)
                last_err = f"{slug}:429"
                continue  # retry with a different key
            except _KeyDead as e:
                if prov.needs_key:
                    key_pool.penalize(slug, token, status_code=e.code)
                last_err = f"{slug}:{e.code}"
                continue
            except Exception as e:
                last_err = f"{slug}:{type(e).__name__}:{str(e)[:120]}"
                log.warning("image.fail",
                            extra={"provider": slug, "env": env_name,
                                   "err": last_err})
                break  # non-rate-limit error — try next provider

    raise ImageError(f"all providers failed: {last_err or 'no_providers'}")
