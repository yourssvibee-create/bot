"""Bot 14 main entry point.

Sub-commands:
  research        — run the assurance gate against a seed list, send cards
  distribute      — pick approved gigs and queue a broadcast across all platforms
  health_audit    — daily account health audit + proxy pool refresh
  poll_orders     — pull pending order drafts, send approval cards
  create_gigs     — create approved gigs on Fiverr via Playwright (human-paced)
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Optional

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot11"})
from shared.db import execute, fetch_all
from shared.logging import get_logger
from shared.resilience import account_health, proxy_pool

from src import notify
from src.assurance.gate import assess
from src.delivery.router import deliver as deliver_order

log = get_logger("bot11.orchestrator")

# Seed list — the categories we evaluate each nightly run. Tune freely.
SEED_CATEGORIES = [
    "resume-writing", "cold-email", "newsletter-writing",
    "product-descriptions", "social-media-content",
    "logo-design", "proofreading-editing", "translation",
    "virtual-assistant", "data-entry", "seo",
    "youtube-thumbnails", "pinterest-pins", "etsy-listings",
    "linkedin-profile", "email-copywriting", "sales-letter",
    "app-store-optimization", "book-editing", "legal-writing",
]


def cmd_research(candidates: int) -> int:
    pool = SEED_CATEGORIES[:candidates]
    approved = 0
    for cat in pool:
        try:
            d = assess(cat)
            if d.verdict == "approved":
                # Find the just-persisted candidate to send a card.
                row = fetch_all(
                    "SELECT id FROM bot11_gig_candidates WHERE category=%s ORDER BY researched_at DESC LIMIT 1",
                    (cat,),
                )
                if row:
                    notify.send_gig_candidate_card(
                        row[0]["id"], title=d.suggested_title or cat,
                        category=cat, price=float(d.suggested_price or 0),
                        reasons=d.reasoning,
                    )
                    approved += 1
            log.info("research.%s verdict=%s", cat, d.verdict)
        except Exception as e:
            log.warning("research.exc category=%s err=%s", cat, e)
    log.info("research.summary pool=%d approved=%d", len(pool), approved)
    return 0


def cmd_distribute(platform: str) -> int:
    rows = fetch_all(
        """
        SELECT id, title FROM bot11_gigs
        WHERE status = 'live' AND approved_at IS NOT NULL
        ORDER BY approved_at DESC LIMIT 5
        """
    )
    if not rows:
        log.info("distribute.nothing_live")
        return 0
    # Queue draft posts (status='queued') and send approval cards.
    # Actual posting happens on human tap via approval_handler.
    from src.llm import draft as _draft
    for g in rows:
        content = _draft(
            f"Write a 3-sentence promo for this Fiverr gig titled '{g['title']}'. "
            f"Lead with the outcome, not the service. End with a soft CTA + fiverr link placeholder.",
            system="You are a social copywriter. Output plain text only, no markdown.",
        ).text
        cur_platforms = [platform] if platform != "all" else ["linkedin", "reddit", "pinterest", "instagram", "x"]
        for plat in cur_platforms:
            r = execute(
                """
                INSERT INTO bot11_posts (platform, content, gig_id, status)
                VALUES (%s, %s, %s, 'queued') RETURNING id
                """,
                (plat, content, g["id"]),
            )
            # We cannot RETURNING via shared.db.execute helper; fetch back.
            pid = fetch_all(
                "SELECT id FROM bot11_posts WHERE gig_id=%s AND platform=%s AND status='queued' ORDER BY id DESC LIMIT 1",
                (g["id"], plat),
            )
            if pid:
                notify.send_post_card(pid[0]["id"], platform=plat, content=content)
    return 0


def cmd_health_audit() -> int:
    stats = proxy_pool.refresh(limit_check=200)
    reports = account_health.audit_all()
    log.info("health.audit.summary proxies=%s accounts_scored=%d", stats, len(reports))
    return 0


def cmd_poll_orders() -> int:
    rows = fetch_all(
        """
        SELECT id FROM bot11_orders
        WHERE status IN ('received','drafting')
        ORDER BY created_at ASC
        LIMIT 10
        """
    )
    for r in rows:
        try:
            info = deliver_order(r["id"])
            # Send approval card.
            draft_row = fetch_all(
                "SELECT delivery_payload, (SELECT title FROM bot11_gigs WHERE id=bot11_orders.gig_id) AS gig_title "
                "FROM bot11_orders WHERE id=%s",
                (r["id"],),
            )
            if draft_row:
                payload = draft_row[0].get("delivery_payload") or {}
                notify.send_order_delivery_card(
                    r["id"],
                    gig_title=draft_row[0].get("gig_title") or "(unknown)",
                    preview=payload.get("draft_markdown", "")[:600],
                )
        except Exception as e:
            log.warning("poll_orders.exc order=%s err=%s", r["id"], e)
    return 0


def cmd_create_gigs(headless: bool = True) -> int:
    from src.fiverr.gig_creator import process_approved_queue

    summary = process_approved_queue(headless=headless)
    log.info(
        "create_gigs.summary attempted=%d created=%d failed=%d",
        summary["attempted"], summary["created"], summary["failed"],
    )
    return 0


def main() -> int:
    ap = argparse.ArgumentParser("bot11")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("research")
    r.add_argument("--candidates", type=int, default=20)

    d = sub.add_parser("distribute")
    d.add_argument("--platform", default="all")

    sub.add_parser("health_audit")
    sub.add_parser("poll_orders")

    cg = sub.add_parser("create_gigs")
    cg.add_argument("--headless", action="store_true", default=True)

    args = ap.parse_args()
    if args.cmd == "research":
        return cmd_research(args.candidates)
    if args.cmd == "distribute":
        return cmd_distribute(args.platform)
    if args.cmd == "health_audit":
        return cmd_health_audit()
    if args.cmd == "poll_orders":
        return cmd_poll_orders()
    if args.cmd == "create_gigs":
        return cmd_create_gigs(args.headless)
    return 2


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot11", task="orchestrator",
                       expected_calls=150, expected_tokens=260000):
        sys.exit(main())
