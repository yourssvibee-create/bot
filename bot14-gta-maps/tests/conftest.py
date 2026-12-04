"""Test harness bootstrap.

`src.config` enforces BOT_ID=bot14 at import time (via shared.config.
require_bot_id). We set it before any test module imports src.*.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("BOT_ID", "bot14")
# Any of GROQ_API_KEY / DATABASE_URL being present skips the strict .env
# file check in shared.config.load_env, so tests don't need an on-disk .env.
os.environ.setdefault("DATABASE_URL", "postgres://test@localhost/test")

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
for p in (str(REPO), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)
