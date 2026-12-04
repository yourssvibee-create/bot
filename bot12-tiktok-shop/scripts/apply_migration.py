"""Apply Bot 16 SQL migrations to Supabase Postgres.

Run from bot12-tiktok-shop/ with a populated .env:

    poetry run python scripts/apply_migration.py
    poetry run python scripts/apply_migration.py --file sql/001_bot12_schema.sql
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_BOT_ROOT = _HERE.parent
sys.path.insert(0, str(_BOT_ROOT))

from src import config as _cfg  # noqa: F401 — fires require_bot_id({"bot12"})
from shared.db import tx


def apply(path: Path) -> None:
    sql = path.read_text(encoding="utf-8")
    print(f"[apply] {path.name} ({len(sql):,} chars)")
    with tx() as conn:
        conn.execute(sql)
    print(f"[ok]    {path.name}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "--file",
        default=str(_BOT_ROOT / "sql" / "001_bot12_schema.sql"),
    )
    args = ap.parse_args()
    apply(Path(args.file))
    return 0


if __name__ == "__main__":
    sys.exit(main())
