"""Bot 4 main entry point.

Sub-commands:
  discover     — pull opportunities from 8 sources, upsert bot4_opportunities
  score        — Groq 5-axis score for 'new' rows
  match        — supplier-match top 'scored' rows
  list         — build + publish approved products (gated by BOT4_LISTING_LIVE)
  queue_order  — (webhook already does this; command is for backfill)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot4"})
from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

log = get_logger("bot4.orchestrator")

OUTPUT_DIR = _BOT_ROOT / "output"


def cmd_discover() -> int:
    from src.discovery import scrape_all

    opps = scrape_all()
    for o in opps:
        try:
            execute(
                """
                INSERT INTO bot4_opportunities (source, external_id, title, raw, market, ad_running_days)
                VALUES (%s, %s, %s, %s::jsonb, %s, %s)
                ON CONFLICT (source, external_id) DO NOTHING
                """,
                (o.source, o.external_id, o.title, json.dumps(o.raw), o.market, o.ad_running_days),
            )
        except Exception as e:  # noqa: BLE001
            log.warning("insert %s/%s failed: %s", o.source, o.external_id, e)
    log.info("discover persisted count=%d", len(opps))
    return 0


def cmd_score(limit: int) -> int:
    from src.scoring import score_opportunity
    from src.discovery.scrape import Opportunity

    rows = fetch_all(
        "SELECT * FROM bot4_opportunities WHERE status = 'new' ORDER BY first_seen_at DESC LIMIT %s",
        (limit,),
    )
    for r in rows:
        opp = Opportunity(
            source=r["source"], external_id=r["external_id"] or "", title=r["title"],
            raw=r["raw"] if isinstance(r["raw"], dict) else json.loads(r["raw"]),
            market=r.get("market"), ad_running_days=r.get("ad_running_days"),
            supplier_cost=float(r["supplier_cost"] or 0) if r.get("supplier_cost") else None,
        )
        s = score_opportunity(opp, min_margin_ratio=_cfg.min_margin_ratio())
        if s is None:
            execute(
                "UPDATE bot4_opportunities SET status = 'rejected' WHERE id = %s",
                (r["id"],),
            )
            execute(
                "INSERT INTO bot4_rejected (opportunity_id, reason) VALUES (%s, 'legal_risk')",
                (r["id"],),
            )
            continue
        execute(
            "UPDATE bot4_opportunities SET status = 'scored', score = %s, legal_risk = %s WHERE id = %s",
            (s.total, json.dumps(s.detail), r["id"]),
        )
    log.info("scored count=%d", len(rows))
    return 0


def cmd_match(limit: int) -> int:
    from src.suppliers import match_supplier

    rows = fetch_all(
        "SELECT * FROM bot4_opportunities WHERE status = 'scored' ORDER BY score DESC LIMIT %s",
        (limit,),
    )
    for r in rows:
        prod = fetch_one(
            """
            INSERT INTO bot4_products (opportunity_id, title, status)
            VALUES (%s, %s, 'draft') RETURNING id
            """,
            (r["id"], r["title"]),
        )
        match = match_supplier(r["title"], product_id=str(prod["id"]))
        if match is None:
            execute(
                "INSERT INTO bot4_rejected (opportunity_id, reason) VALUES (%s, 'no_supplier')",
                (r["id"],),
            )
            execute("UPDATE bot4_opportunities SET status = 'rejected' WHERE id = %s", (r["id"],))
            continue
        execute("UPDATE bot4_opportunities SET status = 'matched' WHERE id = %s", (r["id"],))
    log.info("matched count=%d", len(rows))
    return 0


def cmd_list(limit: int) -> int:
    """Build copy + assets + landing + Shopify listing for approved products."""
    from src.copy import generate_copy
    from src.assets import generate_images, generate_video
    from src.listing import publish_product
    from src.landing import deploy_landing

    rows = fetch_all(
        """
        SELECT p.id AS pid, p.title, p.opportunity_id, o.market
        FROM bot4_products p JOIN bot4_opportunities o ON o.id = p.opportunity_id
        WHERE o.status = 'approved' AND p.status = 'draft'
        LIMIT %s
        """,
        (limit,),
    )
    for r in rows:
        work = OUTPUT_DIR / str(r["pid"])
        copy = generate_copy(r["title"], market=r.get("market") or "US")
        imgs = generate_images(r["title"], work / "images")
        generate_video(r["title"], work / "video" / "demo.mp4")

        # Price: supplier_cost * 3× (fallback to $29 if cost unknown).
        sup = fetch_one(
            "SELECT unit_cost FROM bot4_suppliers WHERE product_id = %s ORDER BY preference LIMIT 1",
            (r["pid"],),
        )
        cost = float(sup["unit_cost"] or 10.0) if sup else 10.0
        price = max(round(cost * 3.0, 2), 15.0)

        description_html = _bullets_to_html(copy.bullets) + f"<p>{copy.description}</p>"
        shopify = publish_product(copy.title, description_html, price, [str(p) for p in imgs])

        landing = deploy_landing(
            slug=str(r["pid"])[:8],
            title=copy.title, description=copy.description, bullets=copy.bullets, faq=copy.faq,
            main_image=str(imgs[0]) if imgs else "", price=price, shopify_url=shopify.url,
            seo_title=copy.title, seo_description=copy.seo_description,
        )

        execute(
            """
            UPDATE bot4_products
            SET shopify_product_id = %s, handle = %s, description = %s,
                images = %s::jsonb, variants = %s::jsonb, landing_page_slug = %s,
                status = 'live', listed_at = NOW()
            WHERE id = %s
            """,
            (shopify.product_id, shopify.handle, copy.description,
             json.dumps([str(p) for p in imgs]),
             json.dumps([{"price": price, "cost": cost}]),
             landing.slug, r["pid"]),
        )
        execute(
            """
            INSERT INTO bot4_landing_pages (product_id, slug, vercel_deployment_id, url, seo_title, seo_description)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (slug) DO NOTHING
            """,
            (r["pid"], landing.slug, landing.vercel_deployment_id, landing.url, copy.title, copy.seo_description),
        )
        execute("UPDATE bot4_opportunities SET status = 'listed' WHERE id = %s", (r["opportunity_id"],))
        log.info("listed pid=%s shopify=%s landing=%s", r["pid"], shopify.product_id, landing.url)
    return 0


def _bullets_to_html(bullets: list[str]) -> str:
    inner = "".join(f"<li>{b}</li>" for b in bullets)
    return f"<ul>{inner}</ul>"


def main() -> int:
    ap = argparse.ArgumentParser(prog="bot4")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("discover")
    s2 = sub.add_parser("score"); s2.add_argument("--limit", type=int, default=50)
    s3 = sub.add_parser("match"); s3.add_argument("--limit", type=int, default=10)
    s4 = sub.add_parser("list");  s4.add_argument("--limit", type=int, default=3)

    args = ap.parse_args()
    if args.cmd == "discover":
        return cmd_discover()
    if args.cmd == "score":
        return cmd_score(args.limit)
    if args.cmd == "match":
        return cmd_match(args.limit)
    if args.cmd == "list":
        return cmd_list(args.limit)
    return 1


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot4", task="orchestrator",
                       expected_calls=60, expected_tokens=80000):
        sys.exit(main())
