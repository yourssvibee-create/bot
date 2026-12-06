"""Multi-key pool per LLM provider.

Each provider reads MULTIPLE API keys from env and rotates through them.
A 429 or quota error cools the offending key for `KEY_COOLDOWN_SEC` while
the rest of the pool keeps serving traffic. When every key in a provider
is cooling, the pool reports `enabled=False` and the router moves to the
next provider.

Env conventions — each provider is discovered under TWO prefixes:

    (preferred, shared-pool) LLM_POOL_GEMINI_1, LLM_POOL_GEMINI_2, ... _N
    (legacy per-bot)         GEMINI_API_KEY, GEMINI_API_KEY_1 ... _N

Both are scanned; the union (dedup by value) is the pool.

Supported providers:

    groq        -> LLM_POOL_GROQ_* / GROQ_API_KEY
    gemini      -> LLM_POOL_GEMINI_* / GEMINI_API_KEY
    nvidia      -> LLM_POOL_NVIDIA_* / NVIDIA_API_KEY
    openrouter  -> LLM_POOL_OPENROUTER_* / OPENROUTER_API_KEY
    grok        -> LLM_POOL_GROK_* / GROK_API_KEY   (xAI; https://api.x.ai/v1)
    cloudflare  -> LLM_POOL_CLOUDFLARE_* (Workers AI)
    cohere      -> LLM_POOL_COHERE_*
    huggingface -> LLM_POOL_HUGGINGFACE_*
    zai         -> LLM_POOL_ZAI_*  (GLM Flash)
    siliconflow -> LLM_POOL_SILICONFLOW_*

No hard cap on pool size — add as many as you have. The pool state lives
in-process; a worker restart loses cooldown memory, which is fine because
the next 429 immediately re-cools the key.
"""
from __future__ import annotations

import os
import re
import threading
import time
from dataclasses import dataclass, field
from typing import Iterable

from ..config import get, is_placeholder
from ..logging import get_logger

log = get_logger("llm.key_pool")

# Default cooldown when a key gets rate-limited. 90s covers the typical
# per-minute buckets; shorter wastes retries, longer wastes keys.
KEY_COOLDOWN_SEC = int(os.environ.get("LLM_KEY_COOLDOWN_SEC", "90"))

# Hard-penalty cooldown for 401/403/invalid-key — longer, since the key
# is likely dead until a human rotates it.
KEY_DEAD_COOLDOWN_SEC = int(os.environ.get("LLM_KEY_DEAD_COOLDOWN_SEC", "3600"))

# Env prefix per provider slug.
# First prefix in the tuple is preferred (shared pool); extras are legacy
# per-bot names scanned for backward-compat during migration.
PREFIXES: dict[str, tuple[str, ...]] = {
    "groq":        ("LLM_POOL_GROQ", "GROQ_API_KEY"),
    "gemini":      ("LLM_POOL_GEMINI", "GEMINI_API_KEY"),
    "nvidia":      ("LLM_POOL_NVIDIA", "NVIDIA_API_KEY"),
    "openrouter":  ("LLM_POOL_OPENROUTER", "OPENROUTER_API_KEY"),
    "grok":        ("LLM_POOL_GROK", "GROK_API_KEY"),
    "cloudflare":  ("LLM_POOL_CLOUDFLARE", "CLOUDFLARE_AI_TOKEN", "CF_WORKERS_AI_TOKEN"),
    "cohere":      ("LLM_POOL_COHERE", "COHERE_API_KEY"),
    "huggingface": ("LLM_POOL_HUGGINGFACE", "HUGGINGFACE_API_KEY", "HUGGINGFACE_API_TOKEN", "HF_TOKEN"),
    "zai":         ("LLM_POOL_ZAI", "ZAI_API_KEY", "GLM_API_KEY"),
    "siliconflow": ("LLM_POOL_SILICONFLOW", "SILICONFLOW_API_KEY"),
}


@dataclass
class _KeyState:
    value: str
    env_name: str
    cooldown_until: float = 0.0        # epoch seconds
    consecutive_fails: int = 0
    used: int = 0


@dataclass
class _Pool:
    provider: str
    keys: list[_KeyState] = field(default_factory=list)
    cursor: int = 0
    lock: threading.Lock = field(default_factory=threading.Lock)


_POOLS: dict[str, _Pool] = {}
_POOLS_LOCK = threading.Lock()
# How often (seconds) we re-scan env for newly-added keys. Lets the operator
# `export GEMINI_API_KEY_11=...` and have it picked up without a restart.
_RESCAN_INTERVAL_SEC = 60
_last_scan_at: dict[str, float] = {}


# ── discovery ───────────────────────────────────────────────────────────────

_SUFFIX_RE = re.compile(r"^(?P<base>[A-Z0-9_]+?)(?:_(?P<n>\d+))?$")


def _discover_env_keys(prefix: str) -> list[tuple[str, str]]:
    """Return [(env_name, value), ...] for every env var matching:
    PREFIX, PREFIX_1, PREFIX_2, ..., in numeric order (PREFIX first).
    Placeholder / empty values are filtered. Order is stable."""
    bare = os.environ.get(prefix, "")
    found: list[tuple[int, str, str]] = []
    if bare and not is_placeholder(bare):
        found.append((0, prefix, bare))
    pat = re.compile(rf"^{re.escape(prefix)}_(\d+)$")
    for name, val in os.environ.items():
        m = pat.match(name)
        if not m:
            continue
        if not val or is_placeholder(val):
            continue
        n = int(m.group(1))
        # _0 and _1 are both aliases for the bare prefix if it exists; dedupe.
        if n == 0:
            continue
        found.append((n, name, val))
    # Dedupe by value: if the operator set PREFIX and PREFIX_1 to the same
    # key, we only count it once.
    seen_vals: set[str] = set()
    unique: list[tuple[int, str, str]] = []
    for n, name, val in sorted(found, key=lambda t: t[0]):
        if val in seen_vals:
            continue
        seen_vals.add(val)
        unique.append((n, name, val))
    return [(name, val) for _, name, val in unique]


def _get_pool(provider: str) -> _Pool:
    prefixes = PREFIXES.get(provider)
    if prefixes is None:
        raise KeyError(f"unknown provider for key pool: {provider}")
    now = time.time()
    with _POOLS_LOCK:
        pool = _POOLS.get(provider)
        last = _last_scan_at.get(provider, 0.0)
        if pool is None or (now - last) > _RESCAN_INTERVAL_SEC:
            discovered: list[tuple[str, str]] = []
            seen_vals: set[str] = set()
            for prefix in prefixes:
                for env_name, val in _discover_env_keys(prefix):
                    if val in seen_vals:
                        continue
                    seen_vals.add(val)
                    discovered.append((env_name, val))
            if pool is None:
                pool = _Pool(provider=provider)
                _POOLS[provider] = pool
            with pool.lock:
                # Keep existing cooldown state on known keys, add newcomers.
                existing_by_value = {k.value: k for k in pool.keys}
                new_keys: list[_KeyState] = []
                for env_name, val in discovered:
                    if val in existing_by_value:
                        existing = existing_by_value[val]
                        existing.env_name = env_name  # name may have changed
                        new_keys.append(existing)
                    else:
                        new_keys.append(_KeyState(value=val, env_name=env_name))
                pool.keys = new_keys
                if pool.cursor >= max(len(new_keys), 1):
                    pool.cursor = 0
            _last_scan_at[provider] = now
        return pool


# ── public surface ──────────────────────────────────────────────────────────


def enabled(provider: str) -> bool:
    """True iff at least one key in the pool is not cooling."""
    try:
        pool = _get_pool(provider)
    except KeyError:
        return False
    now = time.time()
    with pool.lock:
        return any(k.cooldown_until <= now for k in pool.keys)


def active_count(provider: str) -> int:
    try:
        pool = _get_pool(provider)
    except KeyError:
        return 0
    now = time.time()
    with pool.lock:
        return sum(1 for k in pool.keys if k.cooldown_until <= now)


def total_count(provider: str) -> int:
    try:
        pool = _get_pool(provider)
    except KeyError:
        return 0
    with pool.lock:
        return len(pool.keys)


def pick(provider: str) -> tuple[str, str]:
    """Return (api_key, env_name) for the next usable key, advancing the
    round-robin cursor. Raises RuntimeError when every key is cooling —
    the provider layer catches that and reports enabled=False upwards."""
    pool = _get_pool(provider)
    now = time.time()
    with pool.lock:
        n = len(pool.keys)
        if n == 0:
            raise RuntimeError(f"{provider}: no keys configured")
        # Walk starting at cursor; skip cooling keys.
        for step in range(n):
            idx = (pool.cursor + step) % n
            k = pool.keys[idx]
            if k.cooldown_until <= now:
                pool.cursor = (idx + 1) % n
                k.used += 1
                return k.value, k.env_name
        raise RuntimeError(f"{provider}: all {n} keys cooling")


def penalize(provider: str, key_value: str, *, status_code: int | None = None,
             cooldown_sec: int | None = None) -> None:
    """Cool `key_value` for this provider. status_code=401/403 ⇒ long cooldown;
    429/5xx/other ⇒ short. Explicit `cooldown_sec` overrides."""
    try:
        pool = _get_pool(provider)
    except KeyError:
        return
    if cooldown_sec is None:
        cooldown_sec = (
            KEY_DEAD_COOLDOWN_SEC
            if status_code in (401, 403)
            else KEY_COOLDOWN_SEC
        )
    now = time.time()
    with pool.lock:
        for k in pool.keys:
            if k.value == key_value:
                k.consecutive_fails += 1
                # Exponential-ish: 1st fail = base, 2nd = 2×, capped at 10×.
                mult = min(k.consecutive_fails, 10)
                k.cooldown_until = now + cooldown_sec * mult
                log.info("key_cooldown",
                         extra={"provider": provider, "env": k.env_name,
                                "status_code": status_code,
                                "cooldown_sec": cooldown_sec * mult,
                                "consecutive_fails": k.consecutive_fails})
                return


def reward(provider: str, key_value: str) -> None:
    """Zero the fail counter for a key after a successful call."""
    try:
        pool = _get_pool(provider)
    except KeyError:
        return
    with pool.lock:
        for k in pool.keys:
            if k.value == key_value and k.consecutive_fails:
                k.consecutive_fails = 0
                return


def snapshot() -> dict[str, dict[str, int]]:
    """Diagnostic: per-provider active/total/used counts."""
    out: dict[str, dict[str, int]] = {}
    for prov in PREFIXES:
        out[prov] = {
            "active": active_count(prov),
            "total": total_count(prov),
        }
    return out


def known_providers() -> Iterable[str]:
    return PREFIXES.keys()
