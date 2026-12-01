"""Bot 14 handler for the shared Telegram approval poll.

Callback contract:
  b14:ga:<candidate_id>     approve gig candidate (creates draft)
  b14:gr:<candidate_id>     reject gig candidate
  b14:gp:<gig_id>           publish approved gig (requires BOT14_LISTING_PUBLISH=true)
  b14:oa:<order_id>         approve order draft, deliver via Fiverr
  b14:or:<order_id>         reject order draft, re-run delivery
  b14:pa:<post_id>          approve a queued social post
  b14:pr:<post_id>          reject a queued social post
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from shared.approval_poll_core import register_callback
from shared.db import execute, fetch_one
from shared.logging import get_logger
from shared.telegram import send_message

from src import config as _cfg  # fires require_bot_id({"bot14"})
from src.gig_builder import publisher as _gig_pub
from src.fiverr import seller_api as _fiverr_api

log = get_logger("bot14.approval")


# ─── Gig-candidate approval ──────────────────────────────────────────────
def _on_gig_approve(cq: dict[str, Any]) -> None:
    cid = cq["data"].split(":", 2)[2]
    row = fetch_one(
        "SELECT * FROM bot14_gig_candidates WHERE id = %s",
        (cid,),
    )
    if not row:
        send_message(f"[BOT14] candidate {cid} not found")
        return
    # Build the spec and create the draft. Re-uses Groq via llm router.
    from src.assurance.gate import GateDecision
    from src.assurance.scorer import ResearchBundle
    from src.gig_builder.spec_generator import generate as gen_spec

    decision = GateDecision(
        category=row["category"],
        verdict="approved",
        reasoning="telegram-approved",
        suggested_title=row.get("suggested_title"),
        suggested_price=float(row["suggested_price"]) if row.get("suggested_price") else None,
        suggested_packages=row.get("suggested_packages") or {},
        bundle=ResearchBundle(category=row["category"]),
    )
    spec = gen_spec(decision)
    r = _gig_pub.publish(cid, spec)
    send_message(
        f"[BOT14] gig draft created id={r.gig_id} path={r.path_used} status={r.status}"
        + (f"\nurl: {r.fiverr_url}" if r.fiverr_url else "")
    )


def _on_gig_reject(cq: dict[str, Any]) -> None:
    cid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot14_gig_candidates SET gate_decision='rejected', rejection_reason='human_tap' WHERE id=%s",
        (cid,),
    )
    send_message(f"[BOT14] candidate {cid} rejected")


def _on_gig_publish(cq: dict[str, Any]) -> None:
    gid = cq["data"].split(":", 2)[2]
    try:
        _gig_pub.mark_live(gid)
        send_message(f"[BOT14] gig {gid} flipped live")
    except PermissionError as e:
        send_message(f"[BOT14] refused: {e}")


# ─── Order delivery approval ─────────────────────────────────────────────
def _on_order_approve(cq: dict[str, Any]) -> None:
    oid = cq["data"].split(":", 2)[2]
    row = fetch_one(
        "SELECT fiverr_order_id, delivery_payload FROM bot14_orders WHERE id=%s",
        (oid,),
    )
    if not row:
        send_message(f"[BOT14] order {oid} not found")
        return
    text = (row["delivery_payload"] or {}).get("draft_markdown", "")
    attachments = (row["delivery_payload"] or {}).get("attachments", [])
    r = _fiverr_api.deliver(row["fiverr_order_id"], text=text, attachments=attachments)
    send_message(f"[BOT14] order {oid} delivery attempt ok={r.get('ok')} status={r.get('status_code')}")


def _on_order_reject(cq: dict[str, Any]) -> None:
    oid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot14_orders SET status='drafting' WHERE id=%s",
        (oid,),
    )
    send_message(f"[BOT14] order {oid} sent back for redraft")


# ─── Social post approval ────────────────────────────────────────────────
def _on_post_approve(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    row = fetch_one(
        "SELECT account_id, platform, content, media_urls, gig_id FROM bot14_posts WHERE id=%s",
        (pid,),
    )
    if not row:
        send_message(f"[BOT14] post {pid} not found")
        return
    from src.distribution.dispatcher import post as _post
    r = _post(row["platform"], row["account_id"], row["content"], list(row["media_urls"] or []), gig_id=row["gig_id"])
    send_message(
        f"[BOT14] post {pid} platform={row['platform']} "
        f"ok={getattr(r, 'ok', None)} chain={getattr(r, 'attempted_clients', [])} "
        f"url={getattr(r, 'url', None)}"
    )


def _on_post_reject(cq: dict[str, Any]) -> None:
    pid = cq["data"].split(":", 2)[2]
    execute(
        "UPDATE bot14_posts SET status='failed', error_log=COALESCE(error_log,'')||'; rejected_by_human' WHERE id=%s",
        (pid,),
    )
    send_message(f"[BOT14] post {pid} rejected")


# ─── Morning digest provider ─────────────────────────────────────────────
# Surfaces bot14's pending gig candidates + order drafts in the shared
# approval-digest card alongside bot1/bot2/bot7 items. Callback prefixes
# match the handlers above so taps route back to this module.
from shared.digest_registry import PendingItem, register_pending_provider  # noqa: E402
from shared.db import fetch_all  # noqa: E402


def _bot14_pending_provider() -> list[PendingItem]:
    out: list[PendingItem] = []
    try:
        for row in fetch_all(
            "SELECT id, category, suggested_title, suggested_packages "
            "FROM bot14_gig_candidates "
            "WHERE status IN ('approved','pending_review') AND published_at IS NULL "
            "ORDER BY researched_at DESC LIMIT 25"
        ):
            cid = str(row["id"])
            pkg = (row.get("suggested_packages") or {}).get("standard", {}) if isinstance(row.get("suggested_packages"), dict) else {}
            price = pkg.get("price") if isinstance(pkg, dict) else None
            subtitle = f"{row.get('category','')}" + (f" · std ${price}" if price else "")
            out.append(PendingItem(
                bot="bot14",
                item_id=cid,
                title=(row.get("suggested_title") or row.get("category") or cid)[:120],
                subtitle=subtitle[:120],
                approve_cb=f"b14:ga:{cid}",
                reject_cb=f"b14:gr:{cid}",
                edit_cb=f"b14:gp:{cid}",
            ))
    except Exception as e:
        log.warning("bot14.pending_gigs_failed err=%s", e)

    try:
        for row in fetch_all(
            "SELECT id, gig_title, buyer_username, tier, amount "
            "FROM bot14_orders WHERE status='received' "
            "ORDER BY received_at DESC LIMIT 25"
        ):
            oid = str(row["id"])
            amt = row.get("amount")
            subtitle = f"{row.get('buyer_username','?')} · {row.get('tier','?')}"
            if amt is not None:
                subtitle += f" · ${amt}"
            out.append(PendingItem(
                bot="bot14",
                item_id=oid,
                title=f"Order: {(row.get('gig_title') or 'untitled')[:80]}",
                subtitle=subtitle[:120],
                approve_cb=f"b14:oa:{oid}",
                reject_cb=f"b14:or:{oid}",
                edit_cb=f"b14:oa:{oid}",
            ))
    except Exception as e:
        log.warning("bot14.pending_orders_failed err=%s", e)

    return out


# ─── Register with the shared poller ─────────────────────────────────────
register_callback("b14:ga:", _on_gig_approve)
register_callback("b14:gr:", _on_gig_reject)
register_callback("b14:gp:", _on_gig_publish)
register_callback("b14:oa:", _on_order_approve)
register_callback("b14:or:", _on_order_reject)
register_callback("b14:pa:", _on_post_approve)
register_callback("b14:pr:", _on_post_reject)
register_pending_provider(_bot14_pending_provider)
