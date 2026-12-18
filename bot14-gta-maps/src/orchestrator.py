"""Bot 18 main entry point."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot14"})
from shared.db import fetch_all
from shared.logging import get_logger

log = get_logger("bot14.orchestrator")


def cmd_generate(args):
    from src.generator import generate_batch
    from src.preview import build_preview
    from src import notify as _notify
    ids = generate_batch(n=args.n)
    log.info("generate: produced %d maps", len(ids))
    for mid in ids:
        build_preview(mid)
    _dispatch_approval_cards(ids)


def _dispatch_approval_cards(ids: list[str]) -> None:
    from shared.db import fetch_one
    from src import notify as _notify
    for mid in ids:
        row = fetch_one(
            """
            SELECT id, title, race_type, region, vehicle_class, lap_count, checkpoint_count,
                   preview_path, playtest_pred
            FROM bot14_maps WHERE id = %s
            """,
            (mid,),
        )
        if not row:
            continue
        try:
            _notify.send_map_card(
                str(row["id"]),
                title=row.get("title") or "",
                race_type=row.get("race_type") or "",
                region=row.get("region") or "",
                vehicle_class=row.get("vehicle_class") or "",
                lap_count=int(row.get("lap_count") or 1),
                checkpoint_count=int(row.get("checkpoint_count") or 0),
                preview_url=row.get("preview_path"),
                playtest_pred=row.get("playtest_pred") or {},
            )
        except Exception as e:  # noqa: BLE001
            log.warning("approval card failed %s: %s", mid, e)


def cmd_upload(args):
    from src.upload import upload_approved
    log.info("upload: %d", upload_approved(limit=args.limit))


def cmd_scan_creators(args):
    from src.creators import scan_twitch, scan_youtube
    y = scan_youtube()
    t = scan_twitch()
    log.info("scan_creators: youtube=%d twitch=%d", y, t)


def cmd_pitch(args):
    from src.pitch import pitch_round
    log.info("pitch: sent=%d", pitch_round(cap=args.cap))


def cmd_pack(args):
    from src.packs import build_monthly_pack
    log.info("pack: %s", build_monthly_pack())


def cmd_digest(args):
    from src import digest
    digest.weekly_digest()


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("generate"); s.add_argument("-n", type=int, default=_cfg.maps_per_night()); s.set_defaults(fn=cmd_generate)
    s = sub.add_parser("upload"); s.add_argument("--limit", type=int, default=5); s.set_defaults(fn=cmd_upload)
    s = sub.add_parser("scan-creators"); s.set_defaults(fn=cmd_scan_creators)
    s = sub.add_parser("pitch"); s.add_argument("--cap", type=int, default=None); s.set_defaults(fn=cmd_pitch)
    s = sub.add_parser("pack"); s.set_defaults(fn=cmd_pack)
    s = sub.add_parser("digest"); s.set_defaults(fn=cmd_digest)

    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot14", task="orchestrator",
                       expected_calls=10, expected_tokens=10000):
        main()
