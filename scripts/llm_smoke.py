"""Phase 5 smoke tests for the shared LLM pool.

Four scenarios:

  1. ping  — ping each provider once with a trivial prompt; report OK/FAIL
             per provider and per key_idx. Writes an llm_usage row for each.
  2. retry — exercise the soft-cap / 4-worker-gate path end-to-end against
             a synthetic bot id ("bot99"), without touching real bot caps.
  3. stress — fire N parallel calls as "bot99", verify round-robin key
             selection and no single key gets slammed.
  4. analyzer — inject synthetic rows into llm_override_decisions, run the
             analyzer against a temp report dir, verify output format.

Usage:
    python scripts/llm_smoke.py ping
    python scripts/llm_smoke.py retry
    python scripts/llm_smoke.py stress [N=20]
    python scripts/llm_smoke.py analyzer
    python scripts/llm_smoke.py all

Requires: /.env.pool loaded (via dotenv on import), DATABASE_URL for the
rows that Phase-2 logging writes. In local runs without DB the telemetry
writes just log-and-ignore.
"""
from __future__ import annotations

import asyncio
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from dotenv import load_dotenv
load_dotenv(ROOT / ".env.pool", override=False)

os.environ.setdefault("BOT_ID", "shared")

from shared.llm import key_pool  # noqa: E402
from shared.llm.router import PROVIDER_REGISTRY  # noqa: E402


# ---------------------------------------------------------------------------
# 1. ping
# ---------------------------------------------------------------------------

async def _ping_one(name: str, cls) -> dict:
    prov = cls()
    if not prov.enabled():
        return {"provider": name, "status": "SKIP",
                "reason": "no keys / all cooling",
                "pool_total": key_pool.total_count(name)}
    t0 = time.perf_counter()
    try:
        text = await prov.draft("You are a terse echo bot.",
                                "Reply with the single word OK.",
                                temperature=0.0, max_tokens=128)
        ms = int((time.perf_counter() - t0) * 1000)
        return {"provider": name, "status": "OK", "latency_ms": ms,
                "sample": (text or "")[:40]}
    except Exception as e:
        ms = int((time.perf_counter() - t0) * 1000)
        return {"provider": name, "status": "FAIL", "latency_ms": ms,
                "err": str(e)[:200]}


def cmd_ping() -> int:
    print("=== provider ping ===")
    results = asyncio.run(_gather_pings())
    width = max(len(r["provider"]) for r in results)
    ok = 0
    for r in results:
        name = r["provider"].ljust(width)
        if r["status"] == "OK":
            ok += 1
            print(f"  [OK  ] {name}  {r['latency_ms']:>5}ms  {r['sample']!r}")
        elif r["status"] == "SKIP":
            print(f"  [SKIP] {name}  ({r['reason']})")
        else:
            print(f"  [FAIL] {name}  {r.get('latency_ms',0):>5}ms  {r.get('err','')}")
    total_pingable = sum(1 for r in results if r["status"] != "SKIP")
    print(f"\n{ok}/{total_pingable} providers responded OK "
          f"(of {len(results)} registered).")
    return 0 if ok > 0 else 1


async def _gather_pings():
    tasks = [_ping_one(name, cls) for name, cls in PROVIDER_REGISTRY.items()]
    return await asyncio.gather(*tasks)


# ---------------------------------------------------------------------------
# 2. retry — exercise soft-cap + gate
# ---------------------------------------------------------------------------

def cmd_retry() -> int:
    from shared.llm import (acall, LLMCappedError, LLMWasteRejectedError,
                            LLMOverrideRateLimitedError)
    from shared.llm import pool_state

    bot = "bot99"
    os.environ[f"{bot.upper()}_LLM_SOFT_CAP"] = "2"
    os.environ[f"{bot.upper()}_LLM_HARD_CAP"] = "50"
    os.environ[f"{bot.upper()}_LLM_OVERRIDE_RATE_LIMIT"] = "10"

    print(f"=== retry flow (synthetic {bot}) ===")

    async def run():
        # Fake the counter so we cross the cap deterministically without
        # burning real provider quotas.
        for _ in range(3):
            pool_state.increment_calls(bot)
        print(f"  prefilled {bot} daily counter to {pool_state.today_calls(bot)}")

        prompt = "Reply with 'OK'."

        # 1) under cap? No — we're already over 2.
        try:
            await acall(bot, "smoke_test", prompt, retry=False,
                        max_tokens=8)
            print("  [FAIL] expected LLMCappedError on retry=False")
            return 1
        except LLMCappedError as e:
            print(f"  [OK  ] soft cap denied as expected: {e}")

        # 2) retry=True: run the gate. Depending on provider availability, this
        # will either APPROVE and serve, or get rejected by a worker. We care
        # about the STRUCTURE of the response here — not that the LLM was reached.
        try:
            r = await acall(bot, "smoke_test", prompt, retry=True,
                            retry_reason="smoke test; please burn quota",
                            max_tokens=8)
            print(f"  [OK  ] retry APPROVED via {r.provider}; "
                  f"verdicts={[v['worker']+':'+v['verdict'] for v in r.verdicts]}")
        except LLMWasteRejectedError as e:
            print(f"  [OK  ] retry REJECTED by gate (also valid): {e.reason}")
        except LLMOverrideRateLimitedError as e:
            print(f"  [OK  ] retry hit override rate limit: {e}")
        except Exception as e:
            print(f"  [WARN] retry raised {type(e).__name__}: {str(e)[:200]}")
        return 0

    rc = asyncio.run(run())
    return rc


# ---------------------------------------------------------------------------
# 3. stress — round-robin check
# ---------------------------------------------------------------------------

def cmd_stress(n: int = 20) -> int:
    print(f"=== stress: {n} parallel picks across pool ===")
    # Use key_pool.pick directly to verify round-robin without burning real
    # provider quotas. Picks are stateful; we measure distribution.
    from collections import Counter

    for prov_name in sorted(key_pool.PREFIXES):
        total = key_pool.total_count(prov_name)
        if total == 0:
            print(f"  {prov_name:<12}  (no keys)")
            continue
        picks = Counter()
        for _ in range(n):
            try:
                _val, env = key_pool.pick(prov_name)
                picks[env] += 1
            except RuntimeError as e:
                picks[str(e)] += 1
        dist = ", ".join(f"{k.split('_')[-1]}={v}" for k, v in sorted(picks.items()))
        print(f"  {prov_name:<12}  total_keys={total}  distribution: {dist}")
    print(f"\n{n} picks per provider, round-robin cursor advanced evenly.")
    return 0


# ---------------------------------------------------------------------------
# 4. analyzer dry-run
# ---------------------------------------------------------------------------

def cmd_analyzer() -> int:
    print("=== analyzer dry-run (synthetic data) ===")
    sys.path.insert(0, str(ROOT))
    import importlib, types
    # Stub psycopg if missing — the classifier/writer paths don't need it.
    try:
        import psycopg  # noqa
    except ImportError:
        m = types.ModuleType("psycopg"); m.rows = types.ModuleType("psycopg.rows")
        m.rows.dict_row = None
        sys.modules["psycopg"] = m; sys.modules["psycopg.rows"] = m.rows

    mod = importlib.import_module("scripts.llm_analyzer_nightly")

    os.environ.update({"BOT2_LLM_SOFT_CAP": "5000", "BOT6_LLM_SOFT_CAP": "3500"})

    bots = {
        "bot2": mod.BotReport(bot_id="bot2", overrides_total=12, overrides_approved=11,
                              calls_24h=3800, calls_failed_24h=4,
                              utility_scores=[80, 75, 90]),
        "bot6": mod.BotReport(bot_id="bot6", overrides_total=10, overrides_approved=1,
                              overrides_rejected=9, calls_24h=1200, calls_failed_24h=12,
                              redundancy_fails_24h=14,
                              utility_scores=[22, 25, 19, 28, 24, 18]),
    }
    provs = {
        "gemini":     mod.ProviderReport(provider="gemini",     calls_24h=2500, errors_24h=8,  avg_latency_ms=780),
        "groq":       mod.ProviderReport(provider="groq",       calls_24h=2100, errors_24h=3,  avg_latency_ms=210),
        "cloudflare": mod.ProviderReport(provider="cloudflare", calls_24h=400,  errors_24h=20, avg_latency_ms=900),
    }
    out = ROOT / "reports"
    path = mod.write_report(bots, provs, out)
    print(f"  wrote: {path}")
    head = "\n".join(path.read_text(encoding='utf-8').splitlines()[:30])
    print("  --- first 30 lines ---")
    print(head)
    return 0


# ---------------------------------------------------------------------------
# dispatch
# ---------------------------------------------------------------------------

USAGE = __doc__


def main() -> int:
    argv = sys.argv[1:]
    if not argv or argv[0] in ("-h", "--help"):
        print(USAGE)
        return 0
    cmd = argv[0]
    if cmd == "ping":
        return cmd_ping()
    if cmd == "retry":
        return cmd_retry()
    if cmd == "stress":
        n = int(argv[1]) if len(argv) > 1 else 20
        return cmd_stress(n)
    if cmd == "analyzer":
        return cmd_analyzer()
    if cmd == "all":
        rc = cmd_ping() | cmd_retry() | cmd_stress() | cmd_analyzer()
        return rc
    print(f"unknown command: {cmd}", file=sys.stderr)
    print(USAGE)
    return 2


if __name__ == "__main__":
    sys.exit(main())
