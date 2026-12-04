"""Generate the 17-page free growth report.

Voice: data-forward, zero fluff, honest critique. No "you're killing it!"
Report structure (one page each unless noted):
  1. Executive summary — 3 wins, 3 gaps
  2. Follower growth curve + category benchmark
  3. Stream schedule heatmap
  4. Category performance breakdown
  5. Chat velocity by stream
  6. Clip performance + clips-per-stream
  7. Raid in/out patterns
  8. Sub conversion vs similar-size channels
  9. Average view duration trends
 10. VOD performance
 11-14. Deep dives per gap
 15-17. Three specific recommendations

This module computes findings and renders them. The underlying rendering
reuses report.pdf_builder.render(sections) which already exists.
"""
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import llm
from src.report import pdf_builder  # existing renderer

log = get_logger("bot15.report.generator")


@dataclass(frozen=True)
class Finding:
    label: str
    metric_value: float | int | str
    benchmark: float | int | str
    verdict: str   # 'win' | 'gap' | 'neutral'
    explanation: str


def _honest_critique(prompt: str) -> str:
    """Ask the LLM for critique, guard against flattery."""
    out = llm.draft(prompt).text.strip()
    bad = ("killing it", "amazing content", "love your channel")
    if any(b in out.lower() for b in bad):
        out = "Metric is below category median; biggest driver is schedule consistency."
    return out


def _compute_findings(metrics: dict[str, Any], benchmarks: dict[str, Any]) -> list[Finding]:
    findings: list[Finding] = []

    def add(label: str, k: str, lower_is_better: bool = False) -> None:
        v = metrics.get(k)
        b = benchmarks.get(k)
        if v is None or b is None:
            return
        verdict = "neutral"
        if isinstance(v, (int, float)) and isinstance(b, (int, float)):
            diff = (v - b) / max(b, 1e-9)
            if lower_is_better:
                diff = -diff
            verdict = "win" if diff > 0.10 else "gap" if diff < -0.10 else "neutral"
        exp = _honest_critique(
            f"Channel metric: {label}={v}; category median={b}. Give one sentence of "
            "honest, data-first critique or praise — no flattery, no 'keep it up'."
        )
        findings.append(Finding(label=label, metric_value=v, benchmark=b,
                                verdict=verdict, explanation=exp))

    add("Follower growth (30d)", "follower_growth_30d")
    add("Average CCV", "avg_ccv")
    add("Stream count (30d)", "streams_30d")
    add("Average stream length (h)", "avg_stream_hours")
    add("Chat messages / minute", "chat_vpm")
    add("Clips / stream", "clips_per_stream")
    add("Raids in (30d)", "raids_in_30d")
    add("Raids out (30d)", "raids_out_30d")
    add("Sub conversion %", "sub_conversion_pct")
    add("Average view duration (min)", "avd_minutes")
    add("VOD watchtime (30d, h)", "vod_watchtime_30d")
    return findings


def generate_report(*, streamer: dict, metrics: dict, benchmarks: dict,
                    out_dir: Path = Path("data/bot15/reports")) -> Path:
    findings = _compute_findings(metrics, benchmarks)
    wins = [f for f in findings if f.verdict == "win"][:3]
    gaps = [f for f in findings if f.verdict == "gap"][:3]

    sections: list[dict] = [
        {"title": f"{streamer.get('display_name') or streamer['handle']} — Growth report",
         "kind": "exec", "wins": [asdict(w) for w in wins], "gaps": [asdict(g) for g in gaps]},
    ]
    for f in findings:
        sections.append({"title": f.label, "kind": "metric",
                         "value": f.metric_value, "benchmark": f.benchmark,
                         "verdict": f.verdict, "note": f.explanation})

    # Three recommendations
    rec_prompt = (
        "Given these gaps:\n"
        + "\n".join(f"- {g.label}: {g.metric_value} vs {g.benchmark}" for g in gaps)
        + "\nWrite 3 specific, data-backed recommendations for the next 30 days. "
          "Honest critique, no fluff, no 'you got this'. 2 sentences each."
    )
    recs_text = llm.draft(rec_prompt).text.strip()
    sections.append({"title": "Recommendations", "kind": "recs", "body": recs_text})

    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{streamer['id']}_{int(datetime.now(tz=timezone.utc).timestamp())}.pdf"
    pdf_builder.render(sections=sections, out_path=out)

    execute(
        """
        INSERT INTO bot15_reports (streamer_id, pdf_path, findings)
        VALUES (%s, %s, %s::jsonb)
        """,
        (streamer["id"], str(out), _findings_jsonb(findings)),
    )
    return out


def _findings_jsonb(findings: list[Finding]) -> str:
    import json
    return json.dumps([asdict(f) for f in findings])


def recent_finding(streamer_id: str) -> Finding | None:
    rows = fetch_all(
        "SELECT findings FROM bot15_reports WHERE streamer_id = %s "
        "ORDER BY generated_at DESC LIMIT 1",
        (streamer_id,),
    )
    if not rows:
        return None
    raw = rows[0]["findings"]
    gaps = [f for f in raw if f.get("verdict") == "gap"]
    if not gaps:
        return None
    f = gaps[0]
    return Finding(**f)


__all__ = ["Finding", "generate_report", "recent_finding"]
