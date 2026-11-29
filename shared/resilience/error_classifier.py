"""Turn a raw exception / response into a typed decision.

Each platform wrapper catches its native exception and calls
`classify(err, response=...)`. The resulting `ErrorClass` tells the
dispatcher what to do: retry, swap proxy, promote backup, escalate.
"""
from __future__ import annotations

import enum
import re
from typing import Any, Optional


class ErrorClass(enum.Enum):
    TEMP_BAN = "temp_ban"          # pause 24h, retry later
    PERM_BAN = "perm_ban"          # mark role='dead', promote backup
    CAPTCHA = "captcha"            # route to challenge_resolver
    RATE_LIMIT = "rate_limit"      # back off, swap proxy
    NETWORK = "network"            # retry with backoff (same proxy ok)
    AUTH_FAIL = "auth_fail"        # invalidate session, re-login
    UNKNOWN = "unknown"            # log + Telegram alert


_PATTERNS: list[tuple[re.Pattern[str], ErrorClass]] = [
    (re.compile(r"captcha|challenge_required|checkpoint_required", re.I), ErrorClass.CAPTCHA),
    (re.compile(r"account.{0,20}(suspended|disabled|banned)|permanently", re.I), ErrorClass.PERM_BAN),
    (re.compile(r"temporarily.{0,10}(locked|restricted)|action_blocked", re.I), ErrorClass.TEMP_BAN),
    (re.compile(r"rate.?limit|too many requests|429", re.I), ErrorClass.RATE_LIMIT),
    (re.compile(r"login_required|unauthorized|401|invalid.{0,10}(session|cookie|token)", re.I), ErrorClass.AUTH_FAIL),
    (re.compile(r"timeout|timed out|connection reset|dns|refused|unreachable", re.I), ErrorClass.NETWORK),
]


def classify(err: BaseException, *, response: Optional[Any] = None) -> ErrorClass:
    hay = f"{type(err).__name__}: {err}"
    status = getattr(response, "status_code", None)
    if status == 429:
        return ErrorClass.RATE_LIMIT
    if status in (401, 403):
        if response is not None and re.search(r"ban|suspend|disabled", str(getattr(response, "text", "")), re.I):
            return ErrorClass.PERM_BAN
        return ErrorClass.AUTH_FAIL
    for pattern, kind in _PATTERNS:
        if pattern.search(hay):
            return kind
    return ErrorClass.UNKNOWN
