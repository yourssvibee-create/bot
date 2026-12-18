"""Bot 17 orchestrator — one function per GHA workflow entrypoint.

GHA jobs call these via `python -m src.orchestrator <command>`.
"""
from __future__ import annotations

import sys
from typing import Any

from . import config, notify
from .assign import backup_reassigner, bench_router
from .deliver import client_notifier
from .discover import apollo_enricher, dtc_brand_scraper, scorer, youtube_scraper
from .intake import brief_generator, onboarding_form
from .lifecycle import dormant_handler
from .outreach import three_touch_scheduler
from .payout import batch_approval, hold_enforcer
from .qa import groq_auto_qa
from .validators import cost_cap_enforcer, placeholder_guard


def discover() -> dict[str, Any]:
    """04:00 UTC daily — scrape, score, queue top 50."""
    from shared.db import execute

    yt = youtube_scraper.search_channels("podcast") + youtube_scraper.search_channels("business coach")
    dtc = dtc_brand_scraper.find_dtc_brands()
    found = yt + dtc
    kept = 0
    for p in found:
        enriched = apollo_enricher.enrich(domain=p.get("handle")) if p["platform"] != "youtube" else {}
        s = scorer.score({**p, **enriched})
        execute(
            """
            INSERT INTO bot17_prospects
                (source, handle, platform, niche, email, display_name, last_activity, score, score_json)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s::jsonb)
            ON CONFLICT (platform, handle) DO NOTHING
            """,
            (
                p.get("source"),
                p.get("handle"),
                p.get("platform"),
                p.get("niche"),
                enriched.get("email"),
                p.get("display_name"),
                p.get("last_activity"),
                s.get("total", 0),
                __import__("json").dumps(s),
            ),
        )
        kept += 1
    return {"found": len(found), "kept": kept}


def outreach() -> dict[str, Any]:
    """Every 2h — dispatch next batch of outbound touches."""
    cost_cap_enforcer.assert_ok()
    if config.listing_live():
        placeholder_guard.assert_ok()
    results = three_touch_scheduler.dispatch_batch()
    sent = sum(1 for r in results if r.get("sent"))
    skipped = sum(1 for r in results if r.get("skipped"))
    return {"sent": sent, "skipped": skipped, "total": len(results)}


def intake_poll() -> dict[str, Any]:
    """Every 15m — any newly-briefed orders → assignment; stale pending → reassign."""
    pending = onboarding_form.pending_orders()
    assigned = 0
    for order in pending:
        # In prod, onboarding_form.record_response is wired via a Google Forms
        # webhook; this poller only attempts assignment on already-briefed rows.
        pass
    from shared.db import fetch_all

    briefed = fetch_all("SELECT id FROM bot17_orders WHERE status='briefed'")
    for row in briefed:
        brief_generator.generate(row["id"])
        if bench_router.assign(row["id"]).get("ok"):
            assigned += 1
    stale = backup_reassigner.sweep_stale_pending()
    return {"assigned": assigned, "reassigned": len(stale)}


def qa_poll(file_descriptors_by_assignment: dict[int, list[dict]] | None = None) -> dict[str, Any]:
    """Every 30m — run QA on freshly-delivered assignments.

    In prod the file_descriptors come from Drive listings of the per-order
    folder; here we accept them as a parameter for testability.
    """
    from shared.db import fetch_all

    delivered = fetch_all("SELECT id, drive_folder FROM bot17_assignments WHERE status='delivered'")
    decisions: list[dict[str, Any]] = []
    for a in delivered:
        files = (file_descriptors_by_assignment or {}).get(a["id"], [])
        if not files:
            continue
        decisions.append(groq_auto_qa.run(a["id"], files))
    # Client-side 48h silent-approve sweep
    closed = client_notifier.silent_approve_sweep()
    return {"qa_decisions": decisions, "silent_closed": len(closed)}


def weekly_digest() -> dict[str, Any]:
    from shared.db import fetch_one

    agg = fetch_one(
        """
        SELECT
          (SELECT COUNT(*) FROM bot17_orders WHERE created_at > NOW() - INTERVAL '7 days') AS new_orders,
          (SELECT COUNT(*) FROM bot17_orders WHERE status IN ('assigned','in_qa','delivered')) AS in_flight,
          (SELECT COALESCE(SUM(amount_cents),0) FROM bot17_orders
             WHERE created_at > NOW() - INTERVAL '7 days') AS gross_cents,
          (SELECT COALESCE(SUM(amount_cents),0) FROM bot17_payouts
             WHERE created_at > NOW() - INTERVAL '7 days') AS payout_cents
        """
    ) or {}
    gross = (agg.get("gross_cents") or 0) / 100
    payouts = (agg.get("payout_cents") or 0) / 100
    net = gross - payouts
    lines = [
        f"New orders: {agg.get('new_orders', 0)}",
        f"In-flight: {agg.get('in_flight', 0)}",
        f"Gross (7d): ${gross:.0f}",
        f"Freelancer payouts (7d): ${payouts:.0f}",
        f"Net margin (7d): ${net:.0f}",
    ]
    notify.digest(lines)
    dormant = dormant_handler.find_dormant()
    for d in dormant:
        dormant_handler.ping(d["id"], d["client_email"])
    return {"net_usd": net, "dormant_pinged": len(dormant)}


def monthly_payout() -> dict[str, Any]:
    """1st of month — promote held→ready, send batch approval card."""
    config.assert_payout_ok()
    promoted = hold_enforcer.promote_ready()
    card = batch_approval.send_approval_card()
    return {"promoted": len(promoted), "card": card}


COMMANDS = {
    "discover": discover,
    "outreach": outreach,
    "intake_poll": intake_poll,
    "qa_poll": qa_poll,
    "weekly_digest": weekly_digest,
    "monthly_payout": monthly_payout,
}


def main(argv: list[str]) -> int:
    if len(argv) < 2 or argv[1] not in COMMANDS:
        print(f"usage: python -m src.orchestrator {{{','.join(COMMANDS)}}}")
        return 2
    cmd = COMMANDS[argv[1]]
    out = cmd()
    print(out)
    return 0


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot17", task="orchestrator",
                       expected_calls=85, expected_tokens=130000):
        sys.exit(main(sys.argv))
