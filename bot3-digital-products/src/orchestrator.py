"""Bot 3 main entry point.

Sub-commands:
  discover     — scrape 7 sources, upsert bot3_opportunities
  score        — Groq 5-axis score for 'new' rows
  generate     — for 'picked' opportunities: niche dive → content → assets → assemble → price → listing copy
  publish      — publish 'approved' products across Gumroad/Whop/Lemon Squeezy
  f5bot        — ingest F5Bot IMAP inbox, send alert cards
  sales        — poll marketplace sales, upsert bot3_sales
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot3"})
from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

log = get_logger("bot3.orchestrator")

OUTPUT_DIR = _BOT_ROOT / "output"


def _simhash(text: str) -> int:
    """Very light 64-bit SimHash over word tokens for duplicate detection."""
    tokens = [t.lower() for t in text.split() if len(t) > 2]
    if not tokens:
        return 0
    bits = [0] * 64
    for t in tokens:
        h = int(hashlib.md5(t.encode("utf-8")).hexdigest()[:16], 16)
        for i in range(64):
            bits[i] += 1 if (h >> i) & 1 else -1
    out = 0
    for i, b in enumerate(bits):
        if b >= 0:
            out |= (1 << i)
    # Convert to signed 64-bit for Postgres bigint.
    return out - (1 << 64) if out >= (1 << 63) else out


def cmd_discover() -> int:
    from src.discovery import scrape_all

    for o in scrape_all():
        try:
            execute(
                """
                INSERT INTO bot3_opportunities
                  (source, external_id, title, category, raw, observed_price, observed_sales)
                VALUES (%s, %s, %s, %s, %s::jsonb, %s, %s)
                ON CONFLICT (source, external_id) DO NOTHING
                """,
                (o.source, o.external_id, o.title, o.category, json.dumps(o.raw),
                 o.observed_price, o.observed_sales),
            )
        except Exception as e:  # noqa: BLE001
            log.warning("insert %s/%s failed: %s", o.source, o.external_id, e)
    return 0


def cmd_score(limit: int) -> int:
    from src.scoring import score_opportunity
    from src.discovery.scrape import Opportunity

    rows = fetch_all(
        "SELECT * FROM bot3_opportunities WHERE status = 'new' ORDER BY first_seen_at DESC LIMIT %s",
        (limit,),
    )
    for r in rows:
        opp = Opportunity(
            source=r["source"], external_id=r["external_id"] or "",
            title=r["title"], category=r.get("category"),
            raw=r["raw"] if isinstance(r["raw"], dict) else json.loads(r["raw"]),
            observed_price=float(r["observed_price"]) if r.get("observed_price") else None,
            observed_sales=int(r["observed_sales"]) if r.get("observed_sales") else None,
        )
        s = score_opportunity(opp)
        if s is None:
            execute("UPDATE bot3_opportunities SET status = 'rejected' WHERE id = %s", (r["id"],))
            execute(
                "INSERT INTO bot3_rejected (opportunity_id, reason) VALUES (%s, 'clone_reject')",
                (r["id"],),
            )
            continue
        execute(
            """
            UPDATE bot3_opportunities SET status = 'scored',
              velocity_score = %s, price_score = %s, cloneability_score = %s,
              saturation_score = %s, keyword_score = %s, score = %s
            WHERE id = %s
            """,
            (s.velocity, s.price, s.cloneability, s.saturation, s.keyword, s.total, r["id"]),
        )
    return 0


def cmd_generate(limit: int) -> int:
    """Pull 'picked' opportunities and generate the full product bundle."""
    from src.research import extract_niche_insights
    from src.content import generate_content
    from src.assets import generate_cover, generate_internal_graphic, generate_promo_video
    from src.assembly import assemble_pdf, assemble_pptx, bundle_zip
    from src.pricing import compute_tiers
    from src.publish import listing_copy_per_marketplace

    picked = fetch_all(
        "SELECT * FROM bot3_opportunities WHERE status = 'picked' ORDER BY score DESC LIMIT %s",
        (limit,),
    )
    for opp in picked:
        title = opp["title"]
        # Dedup: simhash of title across last N days.
        sh = _simhash(title)
        since = datetime.now(timezone.utc) - timedelta(days=_cfg.duplicate_window_days())
        dup = fetch_one(
            "SELECT id FROM bot3_products WHERE content_simhash = %s AND created_at > %s",
            (sh, since),
        )
        if dup:
            execute("UPDATE bot3_opportunities SET status = 'rejected' WHERE id = %s", (opp["id"],))
            execute("INSERT INTO bot3_rejected (opportunity_id, reason) VALUES (%s, 'duplicate')", (opp["id"],))
            continue

        insights = extract_niche_insights(opp.get("category") or title)
        content = generate_content(title, insights)
        work = OUTPUT_DIR / str(opp["id"])
        cover = generate_cover(title, work / "assets" / "cover.png")
        graphic = generate_internal_graphic(content.chapters[0].pull_quote or title, work / "assets" / "quote.png")
        promo = generate_promo_video(title, work / "assets" / "promo.mp4")
        pdf = assemble_pdf(content, work / "bundle" / "ebook.pdf")
        pptx = assemble_pptx(content, work / "bundle" / "notion.pptx")
        zipf = bundle_zip([pdf, pptx, cover, graphic], work / "bundle" / "bundle.zip")

        tiers = compute_tiers(
            competitor_prices=[float(opp["observed_price"] or 0) for _ in range(1)],
            niche=insights.niche,
        )
        copy_per = listing_copy_per_marketplace(title)

        new = fetch_one(
            """
            INSERT INTO bot3_products
              (opportunity_id, title, category, content_outline, content_simhash,
               asset_paths, price_tiers, listing_copy, status)
            VALUES (%s, %s, %s, %s::jsonb, %s, %s::jsonb, %s::jsonb, %s::jsonb, 'draft')
            RETURNING id
            """,
            (opp["id"], title, opp.get("category"),
             json.dumps(content.to_json()), sh,
             json.dumps({"cover": str(cover), "promo": str(promo), "pdf": str(pdf), "pptx": str(pptx), "zip": str(zipf)}),
             json.dumps(tiers.to_json()), json.dumps(copy_per)),
        )
        execute("UPDATE bot3_opportunities SET status = 'generated' WHERE id = %s", (opp["id"],))
        _send_product_card(str(new["id"]), title, tiers.standard["price"])
    return 0


def cmd_publish_one(product_id: str) -> int:
    """Publish a single approved product to all 3 marketplaces."""
    from src.publish import gumroad, whop, lemonsqueezy

    p = fetch_one("SELECT * FROM bot3_products WHERE id = %s", (product_id,))
    if not p:
        raise ValueError("product not found")
    tiers = p["price_tiers"] if isinstance(p["price_tiers"], dict) else json.loads(p["price_tiers"])
    copy_per = p["listing_copy"] if isinstance(p["listing_copy"], dict) else json.loads(p["listing_copy"])
    assets = p["asset_paths"] if isinstance(p["asset_paths"], dict) else json.loads(p["asset_paths"])
    std_price = float(tiers["standard"]["price"])

    gum = gumroad.publish(copy_per["gumroad"]["title"], copy_per["gumroad"]["description"], std_price,
                          Path(assets.get("cover", "")), Path(assets.get("zip", "")))
    wh = whop.publish(copy_per["whop"]["title"], copy_per["whop"]["description"], std_price,
                      Path(assets.get("zip", "")))
    lemon = lemonsqueezy.publish(copy_per["lemonsqueezy"]["title"], copy_per["lemonsqueezy"]["description"], std_price)

    for mkt, res in (("gumroad", gum), ("whop", wh), ("lemonsqueezy", lemon)):
        execute(
            """
            INSERT INTO bot3_listings (product_id, marketplace, external_product_id, url, status, listed_at)
            VALUES (%s, %s, %s, %s, 'live', NOW())
            ON CONFLICT (product_id, marketplace) DO UPDATE
              SET external_product_id = EXCLUDED.external_product_id,
                  url = EXCLUDED.url, status = 'live', listed_at = NOW()
            """,
            (product_id, mkt, res.product_id, res.url),
        )
    execute(
        "UPDATE bot3_products SET status = 'live', listed_at = NOW() WHERE id = %s",
        (product_id,),
    )
    return 0


def cmd_f5bot() -> int:
    from src.f5bot import ingest_once
    return 0 if ingest_once() >= 0 else 1


def cmd_sales() -> int:
    from src.sales import poll_all
    return 0 if poll_all() >= 0 else 1


def _send_product_card(product_id: str, title: str, price: float) -> None:
    import httpx
    from shared.config import get

    token = get("TELEGRAM_BOT_TOKEN")
    chat = get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        return
    httpx.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={
            "chat_id": chat,
            "text": f"[BOT3] Product ready?\n<b>{title[:140]}</b>\nStandard ${price:.2f} — 3 marketplaces\nproduct_id={product_id}",
            "parse_mode": "HTML",
            "reply_markup": {"inline_keyboard": [[
                {"text": "✅ Publish", "callback_data": f"b3:pa:{product_id}"},
                {"text": "❌ Reject",  "callback_data": f"b3:pr:{product_id}"},
            ]]},
        },
        timeout=15,
    )


def main() -> int:
    ap = argparse.ArgumentParser(prog="bot3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("discover")
    s2 = sub.add_parser("score"); s2.add_argument("--limit", type=int, default=40)
    s3 = sub.add_parser("generate"); s3.add_argument("--limit", type=int, default=2)
    s4 = sub.add_parser("publish-one"); s4.add_argument("product_id")
    sub.add_parser("f5bot")
    sub.add_parser("sales")

    args = ap.parse_args()
    if args.cmd == "discover":
        return cmd_discover()
    if args.cmd == "score":
        return cmd_score(args.limit)
    if args.cmd == "generate":
        return cmd_generate(args.limit)
    if args.cmd == "publish-one":
        return cmd_publish_one(args.product_id)
    if args.cmd == "f5bot":
        return cmd_f5bot()
    if args.cmd == "sales":
        return cmd_sales()
    return 1


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot3", task="orchestrator",
                       expected_calls=100, expected_tokens=220000):
        sys.exit(main())
