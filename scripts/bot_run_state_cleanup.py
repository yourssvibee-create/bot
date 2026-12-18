"""Delete bot_run_state rows whose heartbeat is older than 2 hours.

Invoked hourly by .github/workflows/bot-run-state-cleanup.yml.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

try:
    from dotenv import load_dotenv
    pool_env = Path(__file__).resolve().parents[1] / ".env.pool"
    if pool_env.exists():
        load_dotenv(pool_env, override=False)
except Exception:
    pass

os.environ.setdefault("BOT_ID", "shared")

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from shared.llm import pool_db  # noqa: E402


def main() -> int:
    n = pool_db.cleanup_stale_run_state(stale_hours=2)
    print(f"bot_run_state cleanup: deleted {n} stale rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
