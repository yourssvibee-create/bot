"""Bot 6 settings. Loads via shared.config (strict per-bot .env isolation).

All runtime code in bot6 must import from here, not shared.config directly,
so the require_bot_id({"bot6"}) guard is enforced on every import of any
bot6 module.
"""
from __future__ import annotations

import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.config import get, get_bool, get_int, is_placeholder, load_env, require_bot_id

load_env()
require_bot_id({"bot6"})


# ─── Kill-switches (must BOTH be true to publish) ────────────────────────
# Reading env at call-site (not import) so tests can flip it per-case.
def posting_live_enabled() -> bool:
    """Gate for any wire call that would publish a clip to a real platform.

    Returns True only if BOT6_POSTING_LIVE is truthy. Every publisher must
    check this; bypassing is a code smell that `publisher._guard()` catches
    with a PermissionError.
    """
    return get_bool("BOT6_POSTING_LIVE", default=False)


def dry_run_enabled() -> bool:
    return get_bool("BOT6_DRY_RUN", default=True)
