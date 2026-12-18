"""Bot 19 main entry point."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot15"})
from shared.db import fetch_all
from shared.logging import get_logger

log = get_logger("bot15.orchestrator")


def cmd_discover(args):
    from src.discover import discover_streamers, enrich_streamer
    added = discover_streamers(per_language=args.per_language)
    new_rows = fetch_all(
        "SELECT id FROM bot15_streamers WHERE status = 'new' ORDER BY follower_count DESC LIMIT %s",
        (args.enrich_limit,),
    )
    enriched = 0
    for r in new_rows:
        try:
            enrich_streamer(str(r["id"]))
            enriched += 1
        except Exception as e:  # noqa: BLE001
            log.warning("enrich failed %s: %s", r["id"], e)
    log.info("discover: added=%d enriched=%d", added, enriched)


def cmd_report(args):
    from src.report import build_report
    rows = fetch_all(
        "SELECT id FROM bot15_streamers WHERE status = 'enriched' "
        "ORDER BY follower_count DESC LIMIT %s",
        (args.limit,),
    )
    built = 0
    for r in rows:
        if build_report(str(r["id"])):
            built += 1
    log.info("report: built=%d", built)


def cmd_pitch(args):
    from src.pitch import send_email_pitch, send_dm_pitch
    rows = fetch_all(
        "SELECT r.id FROM bot15_reports r WHERE r.status = 'approved' "
        "ORDER BY r.approved_at ASC LIMIT %s",
        (args.limit,),
    )
    sent = 0
    for r in rows:
        if send_email_pitch(str(r["id"])) or send_dm_pitch(str(r["id"])):
            sent += 1
    log.info("pitch: sent=%d", sent)


def cmd_metrics(args):
    from src.metrics import poll
    log.info("metrics: %s", poll())


def cmd_digest(args):
    from src import digest
    digest.weekly_digest()


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("discover"); s.add_argument("--per-language", type=int, default=400); s.add_argument("--enrich-limit", type=int, default=50); s.set_defaults(fn=cmd_discover)
    s = sub.add_parser("report"); s.add_argument("--limit", type=int, default=30); s.set_defaults(fn=cmd_report)
    s = sub.add_parser("pitch"); s.add_argument("--limit", type=int, default=_cfg.daily_pitch_limit()); s.set_defaults(fn=cmd_pitch)
    s = sub.add_parser("metrics"); s.set_defaults(fn=cmd_metrics)
    s = sub.add_parser("digest"); s.set_defaults(fn=cmd_digest)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot15", task="orchestrator",
                       expected_calls=150, expected_tokens=180000):
        main()
