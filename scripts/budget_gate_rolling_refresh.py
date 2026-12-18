"""Refresh the bot_budget_rolling materialized view.

Invoked every 5 minutes by .github/workflows/budget-gate-refresh.yml.
Exit 0 on success, 1 on failure (so GHA notices).
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

# Pre-load /.env.pool so DATABASE_URL is available in pool-scope.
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
    ok = pool_db.refresh_bot_budget_rolling()
    print(f"bot_budget_rolling refresh: {'ok' if ok else 'FAILED'}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
