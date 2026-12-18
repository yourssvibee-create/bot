"""Bot 6 entrypoint — walks the pipeline layers in order.

Sub-commands:
  seed_sources     — insert bot6_sources from src/sources/seed.py if empty
  discover         — Layer 1: scan sources for new content → bot6_candidates
  download         — Layer 2: yt-dlp + extract audio for N newest candidates
  detect_signals   — Layer 3: audio spikes + transcript + keyword scoring
  score_virality   — Layer 4: Groq LLM rating of surviving windows
  render_clips     — Layer 5+6: vertical reframe + captions + 6 thumbnails
  generate_hooks   — Layer 7a: LLM A/B/C hook variants per ready clip
  notify_approvals — Layer 7b: send approval cards to Telegram
  poll_approvals   — Layer 7c: consume Telegram callbacks (approve/reject)
  publish          — Layer 8: dispatch approved clips via bot2 adapters
  poll_metrics     — Layer 9a: refresh views/likes/comments on posted clips
  seed_bounties    — Layer 9b: insert bot6_bounties rows from env (idempotent)
  claim_bounties   — Layer 9b: submit claims for posts crossing thresholds
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # noqa: F401 — fires require_bot_id
from shared.db import execute, fetch_all
from shared.logging import get_logger

log = get_logger("bot6.orchestrator")


def cmd_seed_sources() -> int:
    from src.sources.discovery import seed_sources_if_empty
    n = seed_sources_if_empty()
    print(f"seeded {n} source rows")
    return 0


def cmd_discover() -> int:
    from src.sources.discovery import discover_all
    n = discover_all()
    print(f"discovery done, {n} new candidates")
    return 0


def cmd_download(limit: int) -> int:
    from src.pipeline.downloader import download
    rows = fetch_all(
        "SELECT id, source_url FROM bot6_candidates WHERE status='scored' "
        "AND window_end_sec > 0 ORDER BY discovered_at DESC LIMIT %s",
        (limit,),
    )
    ok = 0
    for r in rows:
        res = download(str(r["id"]), r["source_url"])
        if res.ok:
            ok += 1
            execute(
                "UPDATE bot6_candidates SET window_end_sec=%s WHERE id=%s",
                (res.duration_sec or r.get("window_end_sec") or 0, r["id"]),
            )
        else:
            execute(
                "UPDATE bot6_candidates SET status='rejected', rejection_reason=%s WHERE id=%s",
                (f"download_failed: {res.error}"[:400], r["id"]),
            )
    print(f"downloaded {ok}/{len(rows)} candidates")
    return 0 if ok == len(rows) else 1


def cmd_detect_signals(limit: int) -> int:
    from src.signals.detector import detect_batch
    n = detect_batch(limit)
    print(f"detect_signals emitted {n} spike-window candidates")
    return 0


def cmd_score_virality(limit: int) -> int:
    from src.scoring.virality import score_batch
    n = score_batch(limit)
    print(f"score_virality passed {n} candidates above floor")
    return 0


def cmd_render_clips(limit: int) -> int:
    from src.render.renderer import render_batch
    ids = render_batch(limit)
    print(f"render_clips produced {len(ids)} clips: {ids}")
    return 0


def cmd_generate_hooks(limit: int) -> int:
    from src.approval.hooks import generate_batch
    ids = generate_batch(limit)
    print(f"generate_hooks produced hooks for {len(ids)} clips")
    return 0


def cmd_notify_approvals(limit: int) -> int:
    from src.approval.notify import notify_batch
    n = notify_batch(limit)
    print(f"notify_approvals sent {n} approval cards")
    return 0


def cmd_poll_approvals() -> int:
    from src.approval.poller import poll_once
    n = poll_once()
    print(f"poll_approvals handled {n} callbacks")
    return 0


def cmd_publish(limit: int) -> int:
    from src.publish.dispatcher import publish_batch
    n = publish_batch(limit)
    print(f"publish dispatched {n} post attempts")
    return 0


def cmd_poll_metrics(limit: int) -> int:
    from src.metrics.poll import poll_once
    n = poll_once(limit)
    print(f"poll_metrics refreshed {n} posts")
    return 0


def cmd_seed_bounties() -> int:
    from src.bounty.whop import seed_bounties
    n = seed_bounties()
    print(f"seed_bounties inserted {n} rows")
    return 0


def cmd_claim_bounties(limit: int) -> int:
    from src.bounty.whop import submit_claims
    n = submit_claims(limit)
    print(f"claim_bounties submitted {n} new claims")
    return 0


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot6", task="orchestrator",
                       expected_calls=600, expected_tokens=500000):
        ap = argparse.ArgumentParser()
        sub = ap.add_subparsers(dest="cmd", required=True)
        sub.add_parser("seed_sources")
        sub.add_parser("discover")
        dl = sub.add_parser("download"); dl.add_argument("--limit", type=int, default=5)
        ds = sub.add_parser("detect_signals"); ds.add_argument("--limit", type=int, default=3)
        sv = sub.add_parser("score_virality"); sv.add_argument("--limit", type=int, default=10)
        rc = sub.add_parser("render_clips");  rc.add_argument("--limit", type=int, default=5)
        gh = sub.add_parser("generate_hooks");  gh.add_argument("--limit", type=int, default=10)
        na = sub.add_parser("notify_approvals"); na.add_argument("--limit", type=int, default=5)
        sub.add_parser("poll_approvals")
        pb = sub.add_parser("publish");  pb.add_argument("--limit", type=int, default=5)
        pm = sub.add_parser("poll_metrics"); pm.add_argument("--limit", type=int, default=200)
        sub.add_parser("seed_bounties")
        cb = sub.add_parser("claim_bounties"); cb.add_argument("--limit", type=int, default=50)
        args = ap.parse_args()
        if args.cmd == "seed_sources":    sys.exit(cmd_seed_sources())
        if args.cmd == "discover":        sys.exit(cmd_discover())
        if args.cmd == "download":        sys.exit(cmd_download(args.limit))
        if args.cmd == "detect_signals":  sys.exit(cmd_detect_signals(args.limit))
        if args.cmd == "score_virality":  sys.exit(cmd_score_virality(args.limit))
        if args.cmd == "render_clips":    sys.exit(cmd_render_clips(args.limit))
        if args.cmd == "generate_hooks":  sys.exit(cmd_generate_hooks(args.limit))
        if args.cmd == "notify_approvals":sys.exit(cmd_notify_approvals(args.limit))
        if args.cmd == "poll_approvals":  sys.exit(cmd_poll_approvals())
        if args.cmd == "publish":         sys.exit(cmd_publish(args.limit))
        if args.cmd == "poll_metrics":    sys.exit(cmd_poll_metrics(args.limit))
        if args.cmd == "seed_bounties":   sys.exit(cmd_seed_bounties())
        if args.cmd == "claim_bounties":  sys.exit(cmd_claim_bounties(args.limit))
