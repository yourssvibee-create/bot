"""Bot 8 main entry point.

Sub-commands:
  discover         — scrape all 6 platforms, upsert bot8_prospects
  qualify          — score + queue top N
  outreach         — queue next batch (approval cards; sends on tap)
  reply_poll       — poll DM inboxes, classify replies, route yes/no
  reconcile        — run monthly commission reconciliation
  digest           — weekly operator + affiliate digests
  nudge_dormant    — re-activation nudge to dormant affiliates
  webhook_server   — run the signup + Stripe webhook listener
  nightly          — discover + qualify + outreach (one cron)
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

from src import config as _cfg  # fires require_bot_id({"bot8"})
from shared.logging import get_logger

log = get_logger("bot8.orchestrator")


def cmd_discover(args) -> None:
    from src.discover import run_all
    counts = run_all(limit_per_platform=args.per_platform)
    log.info("discover complete: %s", counts)


def cmd_qualify(args) -> None:
    from src.qualify import run
    out = run(limit=args.limit)
    log.info("qualify complete: %s", out)


def cmd_outreach(args) -> None:
    from src.outreach import queue_batch
    out = queue_batch(size=args.size)
    log.info("outreach complete: %s", out)


def cmd_reply_poll(args) -> None:
    from src.outreach.reply_monitor import poll
    out = poll()
    log.info("reply_poll complete: %s", out)


def cmd_reconcile(args) -> None:
    from src.pay.reconciler import reconcile_previous_month
    out = reconcile_previous_month()
    log.info("reconcile complete: %s", out)


def cmd_digest(args) -> None:
    from src import digest
    digest.weekly_operator_digest()
    if args.affiliates:
        digest.weekly_affiliate_digest()


def cmd_nudge(args) -> None:
    from src import dormant_nudge
    dormant_nudge.run()


def cmd_webhook(args) -> None:
    from src.track.webhook_listener import run
    run(host=args.host, port=args.port)


def cmd_nightly(args) -> None:
    cmd_discover(args)
    cmd_qualify(args)
    cmd_outreach(args)


def main() -> None:
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("discover"); s.add_argument("--per-platform", type=int, default=50); s.set_defaults(fn=cmd_discover)
    s = sub.add_parser("qualify"); s.add_argument("--limit", type=int, default=None); s.set_defaults(fn=cmd_qualify)
    s = sub.add_parser("outreach"); s.add_argument("--size", type=int, default=None); s.set_defaults(fn=cmd_outreach)
    s = sub.add_parser("reply_poll"); s.set_defaults(fn=cmd_reply_poll)
    s = sub.add_parser("reconcile"); s.set_defaults(fn=cmd_reconcile)
    s = sub.add_parser("digest"); s.add_argument("--affiliates", action="store_true"); s.set_defaults(fn=cmd_digest)
    s = sub.add_parser("nudge_dormant"); s.set_defaults(fn=cmd_nudge)
    s = sub.add_parser("webhook_server"); s.add_argument("--host", default="0.0.0.0"); s.add_argument("--port", type=int, default=8008); s.set_defaults(fn=cmd_webhook)
    s = sub.add_parser("nightly"); s.add_argument("--per-platform", type=int, default=50); s.add_argument("--limit", type=int, default=None); s.add_argument("--size", type=int, default=None); s.set_defaults(fn=cmd_nightly)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot8", task="orchestrator",
                       expected_calls=100, expected_tokens=200000):
        main()
