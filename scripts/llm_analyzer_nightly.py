"""Nightly LLM-pool analyzer.

Reads the last 24h of `llm_usage` and the last 7 days of
`llm_override_decisions`, writes `reports/llm_tuning_YYYY-MM-DD.md`, and
Telegrams a 5-line summary.

Scheduled at 03:00 UTC by .github/workflows/llm-analyzer.yml.

Idempotent: re-running on the same day overwrites the report.
"""
from __future__ import annotations

import os
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path

# Project root on sys.path so `shared.*` imports resolve when run via GHA
# without pip-installing the package.
ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

# Load /.env.pool (shared keys) + any BOT_ID=shared override from the caller.
from dotenv import load_dotenv
load_dotenv(ROOT / ".env.pool", override=False)

from shared import db  # noqa: E402
from shared.logging import get_logger  # noqa: E402

log = get_logger("llm.analyzer")

# ---- thresholds (spec §Phase 3) ----
CAP_UP_RATIO = 0.70     # >70% overrides approved => cap-up
CAP_UP_FACTOR = 1.5     # by +50%
CAP_DOWN_RATIO = 0.30   # <30% approved => cap-down
CAP_DOWN_FACTOR = 0.75  # by -25%
REDUNDANCY_FAILS_PER_DAY = 10
UTILITY_AVG_LOW = 30


@dataclass
class BotReport:
    bot_id: str
    overrides_total: int = 0
    overrides_approved: int = 0
    overrides_rejected: int = 0
    redundancy_fails_24h: int = 0
    utility_scores: list[int] = field(default_factory=list)
    calls_24h: int = 0
    calls_failed_24h: int = 0

    @property
    def approval_rate(self) -> float:
        return self.overrides_approved / self.overrides_total if self.overrides_total else 0.0

    @property
    def utility_avg(self) -> float:
        return sum(self.utility_scores) / len(self.utility_scores) if self.utility_scores else 0.0


@dataclass
class ProviderReport:
    provider: str
    calls_24h: int = 0
    errors_24h: int = 0
    avg_latency_ms: float = 0.0

    @property
    def error_rate(self) -> float:
        return self.errors_24h / self.calls_24h if self.calls_24h else 0.0


# ---- data loaders ----

def load_bot_reports() -> dict[str, BotReport]:
    bots: dict[str, BotReport] = {}

    # 24h usage
    rows = db.fetch_all(
        """SELECT bot_id,
                  COUNT(*)                       AS total,
                  SUM(CASE WHEN success THEN 0 ELSE 1 END) AS failed
             FROM llm_usage
            WHERE ts > now() - interval '24 hours'
         GROUP BY bot_id"""
    )
    for r in rows:
        br = bots.setdefault(r["bot_id"], BotReport(bot_id=r["bot_id"]))
        br.calls_24h = int(r["total"] or 0)
        br.calls_failed_24h = int(r["failed"] or 0)

    # 7-day override decisions
    rows = db.fetch_all(
        """SELECT bot_id, final, worker2_verdict, worker4_utility
             FROM llm_override_decisions
            WHERE ts > now() - interval '7 days'"""
    )
    for r in rows:
        br = bots.setdefault(r["bot_id"], BotReport(bot_id=r["bot_id"]))
        br.overrides_total += 1
        if r["final"] == "APPROVED":
            br.overrides_approved += 1
        elif r["final"] in ("WORKER_REJECTED", "HARD_CAP_REJECTED"):
            br.overrides_rejected += 1
        if r.get("worker4_utility") is not None:
            br.utility_scores.append(int(r["worker4_utility"]))

    # 24h redundancy fails (narrower window — needs daily-noise signal)
    rows = db.fetch_all(
        """SELECT bot_id, COUNT(*) AS n
             FROM llm_override_decisions
            WHERE ts > now() - interval '24 hours'
              AND worker2_verdict = 'FAIL'
         GROUP BY bot_id"""
    )
    for r in rows:
        br = bots.setdefault(r["bot_id"], BotReport(bot_id=r["bot_id"]))
        br.redundancy_fails_24h = int(r["n"] or 0)

    return bots


def load_provider_reports() -> dict[str, ProviderReport]:
    provs: dict[str, ProviderReport] = {}
    rows = db.fetch_all(
        """SELECT provider,
                  COUNT(*) AS total,
                  SUM(CASE WHEN success THEN 0 ELSE 1 END) AS errors,
                  AVG(latency_ms) AS avg_latency
             FROM llm_usage
            WHERE ts > now() - interval '24 hours'
         GROUP BY provider"""
    )
    for r in rows:
        pr = ProviderReport(provider=r["provider"],
                            calls_24h=int(r["total"] or 0),
                            errors_24h=int(r["errors"] or 0),
                            avg_latency_ms=float(r["avg_latency"] or 0))
        provs[pr.provider] = pr
    return provs


def _soft_cap(bot_id: str) -> int:
    v = os.environ.get(f"{bot_id.upper()}_LLM_SOFT_CAP")
    return int(v) if v and v.isdigit() else 1500


# ---- classifiers ----

def classify_cap_up(bots: dict[str, BotReport]) -> list[tuple[str, int, int, float]]:
    """Bots to raise soft cap. Returns [(bot, current_cap, new_cap, approval_rate), ...]."""
    out = []
    for b in bots.values():
        if b.overrides_total >= 5 and b.approval_rate > CAP_UP_RATIO:
            cur = _soft_cap(b.bot_id)
            new = int(cur * CAP_UP_FACTOR)
            out.append((b.bot_id, cur, new, b.approval_rate))
    return sorted(out, key=lambda x: -x[3])


def classify_cap_down(bots: dict[str, BotReport]) -> list[tuple[str, int, int, float]]:
    out = []
    for b in bots.values():
        if b.overrides_total >= 5 and b.approval_rate < CAP_DOWN_RATIO:
            cur = _soft_cap(b.bot_id)
            new = int(cur * CAP_DOWN_FACTOR)
            out.append((b.bot_id, cur, new, b.approval_rate))
    return sorted(out, key=lambda x: x[3])


def classify_code_review(bots: dict[str, BotReport]) -> list[tuple[str, int]]:
    return sorted(
        ((b.bot_id, b.redundancy_fails_24h) for b in bots.values()
         if b.redundancy_fails_24h > REDUNDANCY_FAILS_PER_DAY),
        key=lambda x: -x[1],
    )


def classify_debug(bots: dict[str, BotReport]) -> list[tuple[str, float, int]]:
    return sorted(
        ((b.bot_id, b.utility_avg, len(b.utility_scores)) for b in bots.values()
         if len(b.utility_scores) >= 5 and b.utility_avg < UTILITY_AVG_LOW),
        key=lambda x: x[1],
    )


# ---- cost estimate ----

# Rough per-call cost if the provider were paid (USD). Free tiers = $0.
PROVIDER_COSTS_PAID_PER_1K = {
    "gemini":      0.0,   # free tier
    "groq":        0.0,   # free tier
    "cloudflare":  0.011, # Workers AI: ~$0.011 per 1k neurons; call ~= 1 neuron
    "openrouter":  0.0,   # free tier
    "cohere":      0.0,   # 1000/mo free
    "nvidia":      0.0,   # free preview
    "huggingface": 0.0,
    "zai":         0.0,
    "siliconflow": 0.0,
    "grok":        0.0,
}


def fleet_cost(provs: dict[str, ProviderReport]) -> tuple[float, float]:
    """Return (today_cost_usd, monthly_projection_usd) assuming paid tiers."""
    today = 0.0
    for p in provs.values():
        today += (p.calls_24h / 1000.0) * PROVIDER_COSTS_PAID_PER_1K.get(p.provider, 0.0)
    return today, today * 30


# ---- report writer ----

def write_report(bots: dict[str, BotReport], provs: dict[str, ProviderReport],
                 out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    path = out_dir / f"llm_tuning_{today}.md"

    cap_up = classify_cap_up(bots)
    cap_down = classify_cap_down(bots)
    code_review = classify_code_review(bots)
    debug = classify_debug(bots)
    cost_today, cost_month = fleet_cost(provs)

    total_calls = sum(p.calls_24h for p in provs.values())
    total_errors = sum(p.errors_24h for p in provs.values())
    err_rate = (total_errors / total_calls * 100) if total_calls else 0.0

    lines = [
        f"# LLM Pool — Tuning Report {today}",
        "",
        f"24h window — {total_calls} calls, {total_errors} errors ({err_rate:.1f}%).",
        "",
        "## 1. Bots to CAP-UP (approval rate >70%)",
        "",
    ]
    if cap_up:
        lines.append("| bot | current cap | recommended | approval rate |")
        lines.append("|---|---:|---:|---:|")
        for bid, cur, new, rate in cap_up:
            lines.append(f"| {bid} | {cur} | **{new}** | {rate*100:.0f}% |")
    else:
        lines.append("_None._")
    lines += ["", "## 2. Bots to CAP-DOWN (approval rate <30%)", ""]
    if cap_down:
        lines.append("| bot | current cap | recommended | approval rate |")
        lines.append("|---|---:|---:|---:|")
        for bid, cur, new, rate in cap_down:
            lines.append(f"| {bid} | {cur} | **{new}** | {rate*100:.0f}% |")
    else:
        lines.append("_None._")
    lines += ["", "## 3. Bots to CODE-REVIEW (redundancy fails >10/day)", ""]
    if code_review:
        lines.append("| bot | redundancy fails (24h) | action |")
        lines.append("|---|---:|---|")
        for bid, n in code_review:
            lines.append(f"| {bid} | {n} | add prompt caching |")
    else:
        lines.append("_None._")
    lines += ["", "## 4. Bots to DEBUG (utility avg <30)", ""]
    if debug:
        lines.append("| bot | avg utility | samples | action |")
        lines.append("|---|---:|---:|---|")
        for bid, avg, n in debug:
            lines.append(f"| {bid} | {avg:.0f} | {n} | outputs unused — check downstream consumer |")
    else:
        lines.append("_None._")
    lines += ["", "## 5. Pool stress — provider volumes / errors (24h)", ""]
    lines.append("| provider | calls | errors | err % | avg latency (ms) |")
    lines.append("|---|---:|---:|---:|---:|")
    for p in sorted(provs.values(), key=lambda p: -p.calls_24h):
        lines.append(f"| {p.provider} | {p.calls_24h} | {p.errors_24h} | "
                     f"{p.error_rate*100:.1f}% | {p.avg_latency_ms:.0f} |")
    lines += ["", "## 6. Fleet cost estimate (if using paid tiers)", "",
              f"- Today (24h): **${cost_today:.2f}**",
              f"- Monthly projection: **${cost_month:.2f}**",
              "", "---", "",
              f"_Generated by scripts/llm_analyzer_nightly.py at "
              f"{datetime.now(timezone.utc).isoformat()}_."]

    path.write_text("\n".join(lines), encoding="utf-8")
    log.info("report_written", extra={"path": str(path),
                                      "total_calls": total_calls,
                                      "cap_up": len(cap_up),
                                      "cap_down": len(cap_down)})
    return path


# ---- telegram summary ----

def telegram_summary(bots: dict[str, BotReport], provs: dict[str, ProviderReport],
                     report_path: Path) -> None:
    try:
        from shared import telegram
    except Exception as e:
        log.warning("telegram_import_failed", extra={"err": str(e)[:200]})
        return

    cap_up = classify_cap_up(bots)
    cap_down = classify_cap_down(bots)
    code_review = classify_code_review(bots)
    debug = classify_debug(bots)
    total_calls = sum(p.calls_24h for p in provs.values())
    total_errors = sum(p.errors_24h for p in provs.values())

    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    lines = [
        f"<b>LLM pool — {today}</b>",
        f"<code>{total_calls}</code> calls, <code>{total_errors}</code> errors",
        f"cap-up: {len(cap_up)}, cap-down: {len(cap_down)}",
        f"code-review: {len(code_review)}, debug: {len(debug)}",
        f"full report: <code>{report_path.name}</code>",
    ]
    try:
        telegram.send_message("\n".join(lines))
    except Exception as e:
        log.warning("telegram_send_failed", extra={"err": str(e)[:200]})


# ---- entrypoint ----

def main() -> int:
    bots = load_bot_reports()
    provs = load_provider_reports()
    out_dir = ROOT / "reports"
    path = write_report(bots, provs, out_dir)
    telegram_summary(bots, provs, path)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
