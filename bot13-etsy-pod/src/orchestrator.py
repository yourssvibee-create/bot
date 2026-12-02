"""Bot 13 CLI entrypoint. All nightly steps live here.

Usage:
  python -m src.orchestrator nightly
  python -m src.orchestrator order_poll
  python -m src.orchestrator social_fanout
  python -m src.orchestrator seed_niches --path data/niches.yml
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg, llm, notify
from src.design import dedup, flux_client, prompt_gen, trademark
from src.orders import poller as orders_poller
from src.printify import client as _printify, mockup, product_builder
from src.research import niche_queue, trend_scraper
from src.social import fanout as social_fanout

log = get_logger("bot13.orchestrator")


# ─── Nightly: design generation + approval cards ─────────────────────
def nightly(limit: int | None = None) -> dict:
    budget = limit or _cfg.designs_per_run()
    stats = {"generated": 0, "rejected_tm": 0, "rejected_dup": 0, "queued_for_approval": 0}

    niches = niche_queue.next_niches(limit=5)
    log.info("pulled %d niches", len(niches))
    per_niche = max(1, budget // max(1, len(niches)))

    for niche in niches:
        slug = niche["slug"]
        hints = trend_scraper.pinterest_trends(slug) or [slug]
        plans = prompt_gen.plan_variants(niche=slug, concept_hints=hints,
                                         per_angle=max(1, per_niche // 4))
        for plan in plans:
            try:
                design_id = _process_one(niche, plan, stats)
                if design_id:
                    stats["queued_for_approval"] += 1
            except Exception as e:
                log.exception("plan failed: %s", e)
        niche_queue.mark_run(niche["id"])

    return stats


def _process_one(niche: dict, plan: dict, stats: dict) -> str | None:
    ok, why = trademark.check_prompt(plan["flux_prompt"])
    if not ok:
        stats["rejected_tm"] += 1
        log.info("prompt tm-rejected: %s", why)
        return None

    img_path = flux_client.generate(plan["flux_prompt"])
    stats["generated"] += 1

    sh = dedup.image_hash(img_path)
    if dedup.is_duplicate(sh, plan.get("concept", "")):
        stats["rejected_dup"] += 1
        return None

    printify_image_id = _printify.upload_image(img_path)
    printify_resp = _printify.create_product(
        product_builder.build_payload(
            title=f"{niche['slug']} design",
            description="",
            tags=[],
            image_id=printify_image_id,
            product_type="shirt",
        )
    )
    mockups = mockup.extract_mockup_urls(printify_resp, limit=4)

    safe, notes = trademark.full_check(plan["flux_prompt"], img_path, mockups[0] if mockups else "")
    if not safe:
        stats["rejected_tm"] += 1
        notify.rejection_card("pending", "trademark_full_check", str(notes))
        return None

    row = fetch_one(
        """
        insert into bot13_designs
          (niche_id, angle, flux_prompt, concept, asset_path, simhash,
           trademark_safe, trademark_notes, status)
        values (%s, %s, %s, %s, %s, %s, true, %s, 'pending_approval')
        returning id
        """,
        (niche["id"], plan["angle"], plan["flux_prompt"], plan.get("concept"),
         str(img_path), sh, json.dumps(notes)),
    )
    design_id = row["id"]
    execute(
        "insert into bot13_listings (design_id, title, product_types) values (%s, %s, %s)",
        (design_id, f"{niche['slug']} design", ["shirt", "mug", "tote", "poster"]),
    )

    if _cfg.auto_approve() and niche["trust_score"] >= _cfg.trust_score_threshold():
        execute("update bot13_designs set status = 'approved', approved_at = now() where id = %s",
                (design_id,))
    else:
        notify.design_candidate_card(design_id, niche["slug"], plan["angle"], mockups)

    return design_id


# ─── CLI ─────────────────────────────────────────────────────────────
def main() -> int:
    p = argparse.ArgumentParser("bot13.orchestrator")
    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("nightly")
    sub.add_parser("order_poll")
    sub.add_parser("social_fanout")
    seed = sub.add_parser("seed_niches")
    seed.add_argument("--path", default="data/niches.yml")
    args = p.parse_args()

    if args.cmd == "nightly":
        print(json.dumps(nightly()))
    elif args.cmd == "order_poll":
        print(json.dumps(orders_poller.poll_once()))
    elif args.cmd == "social_fanout":
        print(json.dumps(social_fanout.fanout_pending()))
    elif args.cmd == "seed_niches":
        n = niche_queue.seed_from_yaml(args.path)
        print(json.dumps({"seeded": n}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
