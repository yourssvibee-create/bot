"""Pulls Telegram-approved gig candidates and runs them through the
Fiverr Playwright flow at human pace.

Handler responsibility split:
  * The nightly ``research`` command sends candidate cards.
  * A human taps "Approve" in Telegram.
  * ``src.approval_handler._on_gig_approve`` writes a row into
    ``bot11_gigs`` with status='draft' (via ``gig_builder.publisher``).
  * This module picks any gigs still in status='draft' with no
    ``fiverr_gig_id`` and creates them on Fiverr.

Rate budget: max 5 creates per run, min 20 minutes between calls.
Driven by the ``create_gigs`` subcommand of the orchestrator.
"""
from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src.fiverr import playwright_dashboard as _pw

log = get_logger("bot11.fiverr.gig_creator")

MAX_CREATES_PER_RUN = 5
MIN_INTERVAL_SECONDS = 20 * 60


def _due_rows(limit: int) -> list[dict[str, Any]]:
    return fetch_all(
        """
        SELECT id, title, category, subcategory, price, tier_pricing,
               description, tags, faqs, requirements, assets_dir
        FROM bot11_gigs
        WHERE status = 'draft'
          AND fiverr_gig_id IS NULL
          AND approved_at IS NOT NULL
        ORDER BY approved_at ASC
        LIMIT %s
        """,
        (limit,),
    )


def _spec_from_row(row: dict[str, Any]) -> _pw.GigSpec:
    packages = row.get("tier_pricing") or {}
    if isinstance(packages, str):
        try:
            packages = json.loads(packages)
        except Exception:
            packages = {}
    assets_dir = Path(row.get("assets_dir") or f"output/gig_{row['id']}")
    images: list[Path] = []
    if assets_dir.exists():
        images = sorted([p for p in assets_dir.glob("*.png")])[:3]
    video = None
    if assets_dir.exists():
        vids = list(assets_dir.glob("*.mp4"))
        video = vids[0] if vids else None
    return _pw.GigSpec(
        title=row["title"],
        category=row.get("category") or "",
        subcategory=row.get("subcategory") or "",
        tags=list(row.get("tags") or []),
        packages=packages,
        description=row.get("description") or "",
        faqs=list(row.get("faqs") or []),
        requirements=list(row.get("requirements") or []),
        image_paths=images,
        video_path=video,
    )


def process_approved_queue(headless: bool = True) -> dict[str, Any]:
    """Main entry point. Returns a run summary dict."""
    rows = _due_rows(MAX_CREATES_PER_RUN)
    created = 0
    failed = 0
    results: list[dict[str, Any]] = []
    for i, row in enumerate(rows):
        gig_id = row["id"]
        try:
            spec = _spec_from_row(row)
            publish = _cfg.listing_publish_enabled()
            out = _pw.create_draft(spec, publish=publish, headless=headless)
            execute(
                """
                UPDATE bot11_gigs
                SET fiverr_gig_id = %s,
                    fiverr_url = %s,
                    status = CASE WHEN %s THEN 'live' ELSE 'draft_live' END,
                    created_on_fiverr_at = NOW()
                WHERE id = %s
                """,
                (out["gig_id"], out["url"], publish, gig_id),
            )
            created += 1
            results.append({"gig_id": gig_id, "ok": True, "fiverr_id": out["gig_id"]})
            log.info("gig_creator.ok gig=%s fiverr=%s", gig_id, out["gig_id"])
        except Exception as e:
            failed += 1
            results.append({"gig_id": gig_id, "ok": False, "error": str(e)[:200]})
            execute(
                "UPDATE bot11_gigs SET error_log = COALESCE(error_log,'') || %s WHERE id = %s",
                (f"\ncreate_failed: {str(e)[:200]}", gig_id),
            )
            log.warning("gig_creator.fail gig=%s err=%s", gig_id, e)
        # Human-pace spacing between gigs in the same run.
        if i < len(rows) - 1:
            time.sleep(MIN_INTERVAL_SECONDS)
    return {"attempted": len(rows), "created": created, "failed": failed, "results": results}
