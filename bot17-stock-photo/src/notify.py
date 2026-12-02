"""Telegram card builders for Bot 17.

Five card types from the brief:
  - concept_batch      (b17:c:<concept_id>)             approve/reject a concept
  - image_batch        (b17:ib:<concept_id>)            approve a 12-image grid for one concept
  - image_rendered     (informational — single-image render success)
  - upload_report      (informational — per-platform upload results)
  - royalty_payout     (informational — weekly sales digest)
"""
from __future__ import annotations

from typing import Iterable, Mapping

from shared.telegram import send_approval, send_message


def concept_batch(concept_id: int, title: str, category: str, score: float) -> int | None:
    text = (
        "<b>[BOT17] concept candidate</b>\n"
        f"<b>{_e(title)}</b>\n"
        f"category: <code>{_e(category)}</code>  |  score: {score:.1f}"
    )
    r = send_approval(text, callback_data=f"b17:c:{concept_id}")
    return _msg_id(r)


def image_batch(concept_id: int, title: str, n_images: int, preview_urls: Iterable[str]) -> int | None:
    """One tap-approve for a concept's full image grid (8–12 variants).

    The image grid itself is posted first (sendMediaGroup) by the orchestrator;
    this card carries the approve/reject buttons for the whole batch.
    """
    text = (
        "<b>[BOT17] image batch</b>\n"
        f"<b>{_e(title)}</b>\n"
        f"{n_images} images ready for upload"
    )
    r = send_approval(text, callback_data=f"b17:ib:{concept_id}")
    return _msg_id(r)


def image_rendered(image_id: int, angle: str, palette: str, w: int, h: int) -> None:
    send_message(
        "<b>[BOT17] image rendered</b>\n"
        f"id={image_id}  angle=<code>{_e(angle)}</code>  palette=<code>{_e(palette)}</code>\n"
        f"{w}×{h}px"
    )


def upload_report(concept_id: int, title: str, results: Mapping[str, dict]) -> None:
    lines = [f"<b>[BOT17] upload report</b> concept={concept_id}", f"<b>{_e(title)}</b>", ""]
    for platform, r in results.items():
        mark = "✅" if r.get("ok") else "❌"
        dry = " [dry]" if r.get("dry_run") else ""
        extra = r.get("marketplace_id") or r.get("error") or ""
        n = r.get("n") or ""
        lines.append(f"{mark} {platform}{dry}  n={n}  {_e(str(extra))[:120]}")
    send_message("\n".join(lines))


def royalty_payout(period: str, totals: Mapping[str, float], top_sellers: Iterable[tuple[int, str, float]]) -> None:
    grand = sum(totals.values())
    lines = [f"<b>[BOT17] royalty digest</b> ({_e(period)})", f"total: <b>${grand:.2f}</b>", ""]
    for platform, usd in totals.items():
        lines.append(f"• {platform}: ${usd:.2f}")
    lines.append("")
    lines.append("<b>top sellers</b>")
    for iid, ttl, usd in top_sellers:
        lines.append(f"  #{iid} {_e(ttl)[:60]} — ${usd:.2f}")
    send_message("\n".join(lines))


def _msg_id(r: dict | None) -> int | None:
    try:
        return int((r or {})["result"]["message_id"])
    except Exception:
        return None


def _e(s: str) -> str:
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
