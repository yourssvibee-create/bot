"""Bot 16 main entry point."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot12"})
from shared.logging import get_logger

log = get_logger("bot12.orchestrator")


def cmd_discover(args):
    from src.discover import run_all
    from src.discover.product_enricher import enrich_new
    out = run_all(per_market=args.per_market)
    enriched = enrich_new()
    log.info("discover: %s, enriched=%d", out, enriched)


def cmd_score(args):
    from src.score import run
    log.info("score: %s", run())


def cmd_generate(args):
    from src.generate import run
    log.info("generate: %s", run())


def cmd_dispatch(args):
    from src.dispatch.scheduler import run_batch
    log.info("dispatch: %s", run_batch(size=args.size))


def cmd_metrics(args):
    from src.metrics.poller import poll
    log.info("metrics: %s", poll())


def cmd_commission(args):
    from src.affiliate.commission_poller import poll
    log.info("commission: %s", poll())


def cmd_learn(args):
    from src.learn import run
    log.info("learn: %s", run())


def cmd_digest(args):
    from src import digest
    digest.weekly_digest()


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("discover"); s.add_argument("--per-market", type=int, default=50); s.set_defaults(fn=cmd_discover)
    s = sub.add_parser("score"); s.set_defaults(fn=cmd_score)
    s = sub.add_parser("generate"); s.set_defaults(fn=cmd_generate)
    s = sub.add_parser("dispatch"); s.add_argument("--size", type=int, default=None); s.set_defaults(fn=cmd_dispatch)
    s = sub.add_parser("metrics"); s.set_defaults(fn=cmd_metrics)
    s = sub.add_parser("commission"); s.set_defaults(fn=cmd_commission)
    s = sub.add_parser("learn"); s.set_defaults(fn=cmd_learn)
    s = sub.add_parser("digest"); s.set_defaults(fn=cmd_digest)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot12", task="orchestrator",
                       expected_calls=70, expected_tokens=220000):
        main()
