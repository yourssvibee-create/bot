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
from src.run_state import job_run_state
from src.social import fanout as social_fanout

log = get_logger("bot10.orchestrator")

# Per-design LLM load from claude/budget-sizing-dec18.md (bot10): 7 calls,
# ~8000 tokens. Used to size the bot_run_state.expected_* columns so
# budget-gate worker 6 (work) can answer "how much is left" instead of
# ABSTAIN-ing.
CALLS_PER_DESIGN = 7
TOKENS_PER_DESIGN = 8_000


# ─── Nightly: design generation + approval cards ─────────────────────
def nightly(limit: int | None = None) -> dict:
    budget = limit or _cfg.designs_per_run()
    stats = {"generated": 0, "rejected_tm": 0, "rejected_dup": 0, "queued_for_approval": 0}

    with job_run_state("nightly",
                       expected_calls=budget * CALLS_PER_DESIGN,
                       expected_tokens=budget * TOKENS_PER_DESIGN) as hb:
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
                hb()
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

    # Budget-gate signal: the Flux prompt from llm.flux_prompt actually
    # produced a usable image, so mark its llm_usage row consumed. Worker 4
    # (used_rate) and worker 7 (quality) read this.
    try:
        from shared.llm.pool_db import mark_output_consumed
        uid = plan.get("usage_id")
        if uid:
            mark_output_consumed(uid)
    except Exception as e:  # noqa: BLE001 — telemetry, never block the job
        log.warning("mark_output_consumed failed (non-fatal): %s", e)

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
        insert into bot10_designs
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
        "insert into bot10_listings (design_id, title, product_types) values (%s, %s, %s)",
        (design_id, f"{niche['slug']} design", ["shirt", "mug", "tote", "poster"]),
    )

    if _cfg.auto_approve() and niche["trust_score"] >= _cfg.trust_score_threshold():
        execute("update bot10_designs set status = 'approved', approved_at = now() where id = %s",
                (design_id,))
    else:
        notify.design_candidate_card(design_id, niche["slug"], plan["angle"], mockups)

    return design_id


# ─── CLI ─────────────────────────────────────────────────────────────
def main() -> int:
    p = argparse.ArgumentParser("bot10.orchestrator")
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
        with job_run_state("order_poll", expected_calls=0, expected_tokens=0):
            print(json.dumps(orders_poller.poll_once()))
    elif args.cmd == "social_fanout":
        # Social fan-out writes 1 copy per channel per listing; use the
        # bot10 design budget as an upper bound.
        with job_run_state("social_fanout",
                           expected_calls=_cfg.designs_per_run() * 5,
                           expected_tokens=_cfg.designs_per_run() * 5 * 400):
            print(json.dumps(social_fanout.fanout_pending()))
    elif args.cmd == "seed_niches":
        n = niche_queue.seed_from_yaml(args.path)
        print(json.dumps({"seeded": n}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
