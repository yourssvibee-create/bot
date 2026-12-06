"""Emit the GitHub-Actions env-block to mirror /.env.pool into workflows.

Use:
    python scripts/gha_pool_env_block.py

Prints YAML you can paste under each workflow's `env:` key. For each
`LLM_POOL_<PROV>_<N>` in /.env.pool, it emits a line referencing a GitHub
secret of the same name. You still have to add those secrets in the GitHub
UI once; this script just gives you the exact names and ordering.

The output is safe to commit — it never contains the key values, only
secret references.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POOL = ROOT / ".env.pool"


def main() -> int:
    if not POOL.exists():
        print(f"error: {POOL} not found. Run migrate_llm_pool_phase1.py first.",
              file=sys.stderr)
        return 1
    print("# ---- LLM pool keys (mirror of /.env.pool) ----")
    print("# Add each name below as a GitHub Actions repo secret (same value as the")
    print("# matching line in /.env.pool). key_pool scans these first; legacy")
    print(f"# {'GROQ_API_KEY'}-style secrets still work for backward-compat.")
    for line in POOL.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(LLM_POOL_[A-Z]+_\d+)=", line.strip())
        if m:
            name = m.group(1)
            print(f"      {name}: ${{{{ secrets.{name} }}}}")
    # Non-key env the pool needs
    print("      CLOUDFLARE_ACCOUNT_ID: ${{ secrets.CLOUDFLARE_ACCOUNT_ID }}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
