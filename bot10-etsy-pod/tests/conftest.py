"""Test harness bootstrap for bot10."""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("BOT_ID", "bot10")
os.environ.setdefault("DATABASE_URL", "postgres://test@localhost/test")

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parent
for p in (str(REPO), str(ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)
