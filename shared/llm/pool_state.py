"""In-memory trackers for the shared LLM pool:

- Per-bot daily call counter (UTC day). Used for soft-cap / hard-cap checks.
- Per-provider circuit-breaker state (trips when all keys cool for 30m).
- Prompt-hash dedupe cache (last 24h of successful prompts per bot) used
  by Worker 2 (redundancy).
- Per-bot override-rate tracker (how many overrides approved per hour).

All in-process. A worker restart clears counters, which is acceptable —
Supabase logs are the source of truth; in-memory is just fast-path checks.
"""
from __future__ import annotations

import os
import threading
import time
from collections import defaultdict, deque
from datetime import datetime, timezone
from typing import Deque

_LOCK = threading.Lock()

# ---- per-bot daily usage ----
_daily_calls: dict[tuple[str, str], int] = defaultdict(int)  # (bot_id, utc_day) -> count
_daily_tokens: dict[tuple[str, str], int] = defaultdict(int)  # (bot_id, utc_day) -> tokens

# ---- override rate per bot (hour) ----
_override_times: dict[str, Deque[float]] = defaultdict(deque)  # bot_id -> timestamps

# ---- provider circuit breakers ----
_provider_trips: dict[str, float] = {}  # provider -> trip_until_epoch

# ---- prompt dedupe cache (per bot, last 24h) ----
# bot_id -> deque of (ts, simhash_int, response_text)
_recent_prompts: dict[str, Deque[tuple[float, int, str]]] = defaultdict(deque)
_DEDUPE_TTL_SEC = 86400
_DEDUPE_MAX = 500


def utc_day() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d")


# ---- daily counter ----

def today_calls(bot_id: str) -> int:
    with _LOCK:
        return _daily_calls[(bot_id, utc_day())]


def increment_calls(bot_id: str) -> int:
    with _LOCK:
        key = (bot_id, utc_day())
        _daily_calls[key] += 1
        return _daily_calls[key]


def today_tokens(bot_id: str) -> int:
    with _LOCK:
        return _daily_tokens[(bot_id, utc_day())]


def increment_tokens(bot_id: str, n: int) -> int:
    if n <= 0:
        return today_tokens(bot_id)
    with _LOCK:
        key = (bot_id, utc_day())
        _daily_tokens[key] += n
        return _daily_tokens[key]


def reset_daily_counters(bot_id: str | None = None) -> None:
    """Testing helper: zero today's call+token counters for one bot or all."""
    day = utc_day()
    with _LOCK:
        if bot_id is None:
            _daily_calls.clear()
            _daily_tokens.clear()
            return
        _daily_calls.pop((bot_id, day), None)
        _daily_tokens.pop((bot_id, day), None)


# ---- override rate ----

def override_rate_last_hour(bot_id: str) -> int:
    now = time.time()
    with _LOCK:
        dq = _override_times[bot_id]
        while dq and dq[0] < now - 3600:
            dq.popleft()
        return len(dq)


def record_override(bot_id: str) -> None:
    with _LOCK:
        _override_times[bot_id].append(time.time())


# ---- circuit breakers ----

def provider_tripped(provider: str) -> bool:
    with _LOCK:
        until = _provider_trips.get(provider, 0.0)
        return time.time() < until


def trip_provider(provider: str, duration_sec: int = 1800) -> None:
    with _LOCK:
        _provider_trips[provider] = time.time() + duration_sec


def count_tripped_providers() -> int:
    now = time.time()
    with _LOCK:
        return sum(1 for t in _provider_trips.values() if now < t)


# ---- prompt dedupe cache ----

def simhash64(text: str) -> int:
    """Cheap 64-bit simhash over token hashes. No deps."""
    import hashlib
    bits = [0] * 64
    for tok in text.lower().split():
        h = int.from_bytes(hashlib.md5(tok.encode()).digest()[:8], "big")
        for i in range(64):
            if (h >> i) & 1:
                bits[i] += 1
            else:
                bits[i] -= 1
    out = 0
    for i, b in enumerate(bits):
        if b > 0:
            out |= (1 << i)
    return out


def hamming(a: int, b: int) -> int:
    return bin(a ^ b).count("1")


def remember_prompt(bot_id: str, prompt: str, response: str) -> None:
    """Add a prompt/response to the per-bot dedupe cache."""
    now = time.time()
    sh = simhash64(prompt)
    with _LOCK:
        dq = _recent_prompts[bot_id]
        dq.append((now, sh, response))
        # evict
        while dq and (dq[0][0] < now - _DEDUPE_TTL_SEC or len(dq) > _DEDUPE_MAX):
            dq.popleft()


def find_near_duplicate(bot_id: str, prompt: str, max_distance: int = 8) -> tuple[int, str | None]:
    """Return (distance, cached_response) of the closest recent prompt by simhash.
    If no prompts recorded, returns (65, None)."""
    sh = simhash64(prompt)
    now = time.time()
    best_dist = 65
    best_resp: str | None = None
    with _LOCK:
        dq = _recent_prompts.get(bot_id)
        if not dq:
            return best_dist, None
        for ts, h, resp in dq:
            if ts < now - _DEDUPE_TTL_SEC:
                continue
            d = hamming(sh, h)
            if d < best_dist:
                best_dist = d
                best_resp = resp
    return best_dist, best_resp


# ---- fleet ceiling ----

def fleet_daily_ceiling() -> int:
    return int(os.environ.get("LLM_FLEET_DAILY_CEILING", "200000"))


def fleet_calls_today() -> int:
    day = utc_day()
    with _LOCK:
        return sum(v for (_bot, d), v in _daily_calls.items() if d == day)
