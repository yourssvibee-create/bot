"""Fail-open behaviour + per-bot circuit breaker for the budget gate.

- Fail-open: when the override-decisions table is unreachable, grant at
  `requested * 0.5` and append the decision to a local JSONL for later
  replay, plus fire a Telegram alert.
- Circuit breaker: if a bot has 20+ consecutive gate denies, open the
  circuit for that bot — next request bypasses the gate at `requested *
  0.5` and sends a Telegram alert so a human can look.

Both pieces keep state in process memory, so they are per-worker but
survive a transient DB blip. Persistent state lives in Supabase.
"""
from __future__ import annotations

import json
import os
import tempfile
import threading
import time
from collections import defaultdict
from pathlib import Path
from typing import Any

from ..logging import get_logger

log = get_logger("llm.failover")

_LOCK = threading.Lock()

# Per-bot sliding counter of consecutive denies.
_consecutive_denies: dict[str, int] = defaultdict(int)
# Per-bot open-circuit expiry.
_circuit_open_until: dict[str, float] = {}
# Throttle alerts so one broken bot doesn't spam Telegram.
_last_alert_ts: dict[str, float] = {}
_ALERT_COOLDOWN_SEC = 1800  # 30 min

_CIRCUIT_TTL_SEC = 3600       # open for 1 hour after tripping
_DENY_STREAK_THRESHOLD = 20


# ---------------------------------------------------------------------------
# Local JSONL fallback
# ---------------------------------------------------------------------------

def _fallback_path() -> Path:
    override = os.environ.get("OVERRIDE_DECISIONS_FALLBACK")
    if override:
        return Path(override)
    return Path(tempfile.gettempdir()) / "override_decisions_local.jsonl"


def append_local_decision(record: dict[str, Any]) -> None:
    """Best-effort append of a decision when Supabase is unreachable."""
    path = _fallback_path()
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record, default=str) + "\n")
    except Exception as e:
        log.warning("fallback_write_failed", extra={"err": str(e)[:200]})


# ---------------------------------------------------------------------------
# Telegram alert (best-effort — never raises)
# ---------------------------------------------------------------------------

def alert(reason: str, *, bot_id: str | None = None,
          extra: dict[str, Any] | None = None) -> None:
    """Send a Telegram alert, throttled per-bot to one per _ALERT_COOLDOWN_SEC."""
    key = bot_id or "fleet"
    now = time.time()
    with _LOCK:
        last = _last_alert_ts.get(key, 0.0)
        if now - last < _ALERT_COOLDOWN_SEC:
            return
        _last_alert_ts[key] = now
    try:
        from .. import telegram
        body = f"⚠️ <b>Budget gate alert</b>\nbot: <code>{bot_id or 'fleet'}</code>\n{reason}"
        if extra:
            for k, v in extra.items():
                body += f"\n{k}: <code>{str(v)[:120]}</code>"
        telegram.send_message(body)
    except Exception as e:
        log.warning("telegram_alert_failed", extra={"err": str(e)[:200]})


# ---------------------------------------------------------------------------
# Circuit breaker
# ---------------------------------------------------------------------------

def record_outcome(bot_id: str, approved: bool) -> None:
    """Called from the gate after each decision.
    Resets streak on approve; increments on deny; trips circuit at threshold."""
    with _LOCK:
        if approved:
            _consecutive_denies[bot_id] = 0
            return
        _consecutive_denies[bot_id] += 1
        streak = _consecutive_denies[bot_id]
    if streak >= _DENY_STREAK_THRESHOLD:
        open_circuit(bot_id, streak)


def open_circuit(bot_id: str, streak: int) -> None:
    with _LOCK:
        _circuit_open_until[bot_id] = time.time() + _CIRCUIT_TTL_SEC
        _consecutive_denies[bot_id] = 0  # reset so we don't retrip immediately
    alert(f"circuit breaker OPENED after {streak} consecutive denies — "
          f"gate bypass active for next {_CIRCUIT_TTL_SEC//60} min "
          f"with 0.5× grant", bot_id=bot_id)


def circuit_open(bot_id: str) -> bool:
    now = time.time()
    with _LOCK:
        until = _circuit_open_until.get(bot_id, 0.0)
        if now < until:
            return True
        if until and now >= until:
            # Expired — clean up.
            _circuit_open_until.pop(bot_id, None)
        return False


def reset_bot(bot_id: str) -> None:
    """Testing / ops helper — clear circuit + streak for one bot."""
    with _LOCK:
        _consecutive_denies.pop(bot_id, None)
        _circuit_open_until.pop(bot_id, None)
        _last_alert_ts.pop(bot_id, None)


def reset_all() -> None:
    """Used by tests."""
    with _LOCK:
        _consecutive_denies.clear()
        _circuit_open_until.clear()
        _last_alert_ts.clear()


# ---------------------------------------------------------------------------
# Soft-cap raise (persistent-asking escalation)
# ---------------------------------------------------------------------------

def raise_soft_cap_20pct(bot_id: str, current_cap: int) -> int:
    """Raise this bot's in-process soft cap by 20%, log + alert.

    The env var itself can't be rewritten at runtime in all hosts; we keep
    a per-process override that pool._soft_cap reads.
    """
    new_cap = int(current_cap * 1.2) if current_cap > 0 else current_cap
    _SOFT_CAP_OVERRIDES[bot_id] = new_cap
    alert(f"auto-raised BOT_{bot_id.upper()}_LLM_SOFT_CAP {current_cap} → {new_cap} (+20%)",
          bot_id=bot_id,
          extra={"old": current_cap, "new": new_cap})
    log.info("soft_cap_raised_20pct",
             extra={"bot_id": bot_id, "old": current_cap, "new": new_cap})
    return new_cap


_SOFT_CAP_OVERRIDES: dict[str, int] = {}


def soft_cap_override(bot_id: str) -> int | None:
    return _SOFT_CAP_OVERRIDES.get(bot_id)
