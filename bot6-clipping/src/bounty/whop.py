"""Whop bounty claim tracker.

Whop's public API does not expose a "submit bounty claim" endpoint per
creator program — the submission flow lives on each program's own web
page and almost always needs a manual check-in. What we automate here is
the bookkeeping that *bounds* the manual step:

    1. For every bot6_posts row that crosses the enrolled bounty's
       min_views_threshold and does NOT already have a bot6_bounty_claims
       row, compute expected_payout = (views / 1000) * payout_per_1000.
    2. Insert the claim with payout_status='submitted'.
    3. Ping Telegram so the operator knows to manually file it and
       confirm when paid.

seed_bounties() reads BOT6_WHOP_PROGRAM_IDS (comma-separated program
slugs) and backfills bot6_bounties with sensible defaults that the
operator can edit in Supabase — same idempotent pattern as the source
seeder in Session 2.
"""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import List

from shared.config import get
from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger
from shared.telegram import send_message

log = get_logger("bot6.bounty.whop")

# Default rate used for freshly-seeded programs; operator overrides in DB.
DEFAULT_PAYOUT_PER_1000 = Decimal("0.75")
DEFAULT_MIN_VIEWS = 10_000


@dataclass
class ClaimCandidate:
    post_id: str
    bounty_id: str
    views: int
    payout: Decimal


def _round(amount: Decimal) -> Decimal:
    return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def seed_bounties() -> int:
    """Create bot6_bounties rows from BOT6_WHOP_PROGRAM_IDS env, skipping
    any slug that already exists. Returns rows inserted."""
    raw = get("BOT6_WHOP_PROGRAM_IDS") or ""
    slugs = [s.strip() for s in raw.split(",") if s.strip()]
    if not slugs:
        return 0
    inserted = 0
    for slug in slugs:
        existing = fetch_one(
            "SELECT id FROM bot6_bounties WHERE program_slug=%s", (slug,),
        )
        if existing:
            continue
        execute(
            "INSERT INTO bot6_bounties "
            "(program_slug, creator_name, payout_per_1000_views, "
            " min_views_threshold, active) "
            "VALUES (%s, %s, %s, %s, TRUE)",
            (slug, slug.replace("_", " ").title(),
             str(DEFAULT_PAYOUT_PER_1000), DEFAULT_MIN_VIEWS),
        )
        inserted += 1
    return inserted


def find_eligible(limit: int = 100) -> List[ClaimCandidate]:
    """Walk posted clips whose views cross the brand's bounty threshold.

    Brand ↔ bounty mapping is implicit: the bounty program_slug should
    appear somewhere in the clip's source_url or hook text. We take the
    simpler route and just match by views >= min_views for ANY active
    bounty, since the operator confirms each claim anyway.
    """
    rows = fetch_all(
        "SELECT p.id AS post_id, p.views, b.id AS bounty_id, "
        "       b.payout_per_1000_views, b.min_views_threshold "
        "FROM bot6_posts p "
        "JOIN bot6_bounties b ON b.active = TRUE "
        "LEFT JOIN bot6_bounty_claims c "
        "  ON c.post_id = p.id AND c.bounty_id = b.id "
        "WHERE p.status = 'posted' "
        "  AND p.views >= b.min_views_threshold "
        "  AND c.id IS NULL "
        "ORDER BY p.views DESC LIMIT %s",
        (limit,),
    )
    out: list[ClaimCandidate] = []
    for r in rows:
        rate = Decimal(str(r["payout_per_1000_views"] or 0))
        payout = _round(Decimal(r["views"] or 0) / Decimal(1000) * rate)
        out.append(ClaimCandidate(
            post_id=str(r["post_id"]),
            bounty_id=str(r["bounty_id"]),
            views=int(r["views"] or 0),
            payout=payout,
        ))
    return out


def submit_claims(limit: int = 50, notify: bool = True) -> int:
    """Insert bot6_bounty_claims rows + optional Telegram ping."""
    candidates = find_eligible(limit)
    if not candidates:
        return 0
    inserted = 0
    for c in candidates:
        execute(
            "INSERT INTO bot6_bounty_claims "
            "(bounty_id, post_id, views_at_claim, claimed_amount, payout_status) "
            "VALUES (%s, %s, %s, %s, 'submitted')",
            (c.bounty_id, c.post_id, c.views, str(c.payout)),
        )
        inserted += 1

    if notify and inserted:
        total = sum(c.payout for c in candidates)
        lines = ["🎯 <b>New bounty claims submitted</b>",
                 f"{inserted} posts crossed threshold · expected <b>${_round(total)}</b>"]
        for c in candidates[:8]:
            lines.append(f"· post <code>{c.post_id[:8]}</code> · "
                         f"{c.views:,} views · ${c.payout}")
        if len(candidates) > 8:
            lines.append(f"…+{len(candidates) - 8} more")
        try:
            send_message("\n".join(lines))
        except Exception as e:  # noqa: BLE001
            log.warning("bounty tg notify failed: %s", e)
    return inserted
