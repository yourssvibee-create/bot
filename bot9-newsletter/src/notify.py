"""Telegram card builders for Bot 9.

Four card types from the brief:
  - topic_candidate   (b9:ta: / b9:tr:)
  - newsletter_draft  (b9:na: / b9:nr:)
  - publish_report    (informational)
  - backlink_report   (informational)
"""
from __future__ import annotations

from typing import Iterable

from shared.telegram import send_approval, send_message


def topic_candidate(topic_id: int, title: str, angle: str, keyword: str, trend: float | None) -> None:
    trend_s = f"{trend:.0f}" if trend is not None else "–"
    text = (
        "<b>[BOT9] topic candidate</b>\n"
        f"<b>{_e(title)}</b>\n"
        f"angle: <code>{_e(angle)}</code>  |  kw: <code>{_e(keyword)}</code>  |  trend: {trend_s}"
    )
    send_approval(text, callback_data=f"b9:t:{topic_id}")


def newsletter_draft(edition_id: int, title: str, lead_300: str, targets: Iterable[str]) -> int | None:
    text = (
        "<b>[BOT9] newsletter draft</b>\n"
        f"<b>{_e(title)}</b>\n\n"
        f"<i>{_e(lead_300)}</i>\n\n"
        f"targets: {', '.join(targets)}"
    )
    r = send_approval(text, callback_data=f"b9:n:{edition_id}")
    try:
        return int(r["result"]["message_id"])
    except Exception:
        return None


def publish_report(edition_id: int, title: str, results: dict) -> None:
    lines = [f"<b>[BOT9] publish report</b> ed={edition_id}", f"<b>{_e(title)}</b>", ""]
    for platform, r in results.items():
        mark = "✅" if r.get("ok") else "❌"
        extra = r.get("platform_url") or r.get("error") or ""
        dry = " [dry]" if r.get("dry_run") else ""
        lines.append(f"{mark} {platform}{dry}  {_e(str(extra))[:120]}")
    send_message("\n".join(lines))


def backlink_report(edition_id: int, title: str, live: int, canonical_ok: int, total: int) -> None:
    text = (
        f"<b>[BOT9] backlink report</b> ed={edition_id}\n"
        f"<b>{_e(title)}</b>\n"
        f"live: {live}/{total}  |  canonical-ok: {canonical_ok}/{total}"
    )
    send_message(text)


def _e(s: str) -> str:
    return (
        s.replace("&", "&amp;")
         .replace("<", "&lt;")
         .replace(">", "&gt;")
    )
