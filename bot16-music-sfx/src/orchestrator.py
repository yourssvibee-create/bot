"""Bot 20 main entry point."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot16"})
from shared.db import fetch_all
from shared.logging import get_logger

log = get_logger("bot16.orchestrator")


def cmd_research(args):
    from src.research import scrape_all
    log.info("research: added=%d", scrape_all())


def cmd_score(args):
    from src.score import score_concepts
    log.info("score: %d", score_concepts(limit=args.limit))


def cmd_generate(args):
    from src.generate import generate_suno_batch, generate_stable_audio_batch
    suno = generate_suno_batch(limit=args.suno_limit)
    sa = generate_stable_audio_batch(limit=args.stable_limit)
    log.info("generate: suno=%d stable_audio=%d", suno, sa)


def cmd_qa(args):
    from src.qa import qa_pending
    log.info("qa: %s", qa_pending(limit=args.limit))


def cmd_metadata(args):
    from src.metadata import generate_metadata
    log.info("metadata: %d", generate_metadata(limit=args.limit))


def cmd_notify(args):
    """Send approval card for yesterday's generated+QA-passed batch."""
    from src import notify
    rows = fetch_all(
        """
        SELECT id, title, generator, bpm, duration_s FROM bot16_tracks
        WHERE status = 'pending' AND qa_passed = TRUE
        ORDER BY generated_at DESC LIMIT 20
        """
    )
    if not rows:
        log.info("notify: no pending batch")
        return
    batch_id = str(rows[0]["id"])
    notify.send_batch_card(batch_id, [dict(r) for r in rows])


def cmd_dispatch(args):
    from src.dispatch import dispatch_approved, schedule_promo_pins
    stats = dispatch_approved(limit=args.limit)
    pins = schedule_promo_pins()
    log.info("dispatch: %s pins=%d", stats, pins)


def cmd_royalties(args):
    from src.royalties import poll_royalties
    log.info("royalties: %s", poll_royalties())


def cmd_digest(args):
    from src import digest
    digest.weekly_digest()


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("research"); s.set_defaults(fn=cmd_research)
    s = sub.add_parser("score"); s.add_argument("--limit", type=int, default=50); s.set_defaults(fn=cmd_score)
    s = sub.add_parser("generate"); s.add_argument("--suno-limit", type=int, default=None); s.add_argument("--stable-limit", type=int, default=None); s.set_defaults(fn=cmd_generate)
    s = sub.add_parser("qa"); s.add_argument("--limit", type=int, default=100); s.set_defaults(fn=cmd_qa)
    s = sub.add_parser("metadata"); s.add_argument("--limit", type=int, default=100); s.set_defaults(fn=cmd_metadata)
    s = sub.add_parser("notify"); s.set_defaults(fn=cmd_notify)
    s = sub.add_parser("dispatch"); s.add_argument("--limit", type=int, default=20); s.set_defaults(fn=cmd_dispatch)
    s = sub.add_parser("royalties"); s.set_defaults(fn=cmd_royalties)
    s = sub.add_parser("digest"); s.set_defaults(fn=cmd_digest)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot16", task="orchestrator",
                       expected_calls=350, expected_tokens=170000):
        main()
