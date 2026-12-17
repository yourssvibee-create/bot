"""In-memory rate-limit and circuit-breaker state.

Process-local; durable counters live in Supabase (social_account_registry).
"""
from __future__ import annotations

import threading
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field


@dataclass
class _AccountState:
    recent_requests: deque = field(default_factory=deque)  # timestamps
    posts_today: int = 0
    day_bucket: str = ""
    circuit_open_until: float = 0.0
    consecutive_failures: int = 0


_lock = threading.Lock()
_state: dict[tuple[str, str], _AccountState] = defaultdict(_AccountState)


def _today_bucket() -> str:
    return time.strftime("%Y-%m-%d", time.gmtime())


def _get(bot_id: str, platform: str) -> _AccountState:
    key = (bot_id, platform)
    s = _state[key]
    bucket = _today_bucket()
    if s.day_bucket != bucket:
        s.day_bucket = bucket
        s.posts_today = 0
    return s


def can_request(bot_id: str, platform: str, *, rpm: int) -> tuple[bool, str]:
    with _lock:
        s = _get(bot_id, platform)
        now = time.time()
        if now < s.circuit_open_until:
            return False, f"circuit_open until {int(s.circuit_open_until - now)}s"
        window = now - 60
        while s.recent_requests and s.recent_requests[0] < window:
            s.recent_requests.popleft()
        if len(s.recent_requests) >= rpm:
            return False, f"rpm_exceeded ({rpm}/min)"
        return True, ""


def record_request(bot_id: str, platform: str) -> None:
    with _lock:
        _get(bot_id, platform).recent_requests.append(time.time())


def can_post(bot_id: str, platform: str, *, daily_cap: int) -> tuple[bool, str]:
    with _lock:
        s = _get(bot_id, platform)
        if s.posts_today >= daily_cap:
            return False, f"daily_cap_exceeded ({daily_cap})"
        return True, ""


def record_post(bot_id: str, platform: str) -> None:
    with _lock:
        _get(bot_id, platform).posts_today += 1


def record_failure(bot_id: str, platform: str, *, cooldown_s: int = 300) -> None:
    with _lock:
        s = _get(bot_id, platform)
        s.consecutive_failures += 1
        if s.consecutive_failures >= 3:
            s.circuit_open_until = time.time() + cooldown_s


def record_success(bot_id: str, platform: str) -> None:
    with _lock:
        s = _get(bot_id, platform)
        s.consecutive_failures = 0
        s.circuit_open_until = 0.0
