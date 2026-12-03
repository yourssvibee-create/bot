"""Build the personalized growth-report PDF for a streamer.

Pipeline: analyze.build_highlights → LLM prose → reportlab PDF → notify.send_pitch_card
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg, llm, notify
from src.analyze import build_highlights

log = get_logger("bot19.report")


REPORT_DIR = Path("artifacts/reports")
REPORT_DIR.mkdir(parents=True, exist_ok=True)


def build_report(streamer_id: str) -> str | None:
    """Return the report id, or None if we couldn't build one."""
    highlights = build_highlights(streamer_id)
    if not highlights:
        log.warning("no highlights for streamer %s", streamer_id)
        return None

    prose_prompt = _prose_prompt(highlights)
    prose = llm.draft(prose_prompt)
    pitch_prompt = _pitch_prompt(highlights)
    pitch = llm.draft(pitch_prompt)

    pdf_path = _render_pdf(streamer_id, highlights, prose.text)
    report_row = fetch_one(
        """
        INSERT INTO bot19_reports (streamer_id, pdf_path, highlights_jsonb, pitch_draft, llm_provider)
        VALUES (%s, %s, %s::jsonb, %s, %s)
        RETURNING id
        """,
        (streamer_id, str(pdf_path), json.dumps(highlights), pitch.text, prose.provider),
    )
    report_id = str(report_row["id"]) if report_row else None

    if report_id:
        channel = _choose_channel(streamer_id)
        try:
            notify.send_pitch_card(
                report_id,
                streamer_id,
                display_name=highlights.get("display_name") or "streamer",
                followers=highlights.get("followers", 0),
                avg_viewers=highlights.get("avg_viewers", 0),
                growth_30d=highlights.get("growth_30d", 0),
                top_game=highlights.get("top_game", ""),
                pitch_draft=pitch.text,
                channel=channel,
            )
        except Exception as e:  # noqa: BLE001
            log.warning("telegram card failed: %s", e)
    return report_id


def _choose_channel(streamer_id: str) -> str:
    row = fetch_one("SELECT email FROM bot19_streamers WHERE id = %s", (streamer_id,))
    if row and row.get("email"):
        return "email"
    return "twitch_dm"


def _prose_prompt(h: dict[str, Any]) -> str:
    return (
        f"Write a 5-paragraph personalized growth analysis for the Twitch streamer "
        f"{h.get('display_name')}. Followers: {h.get('followers'):,}. "
        f"Avg viewers: {h.get('avg_viewers'):.0f}. Peak: {h.get('peak_viewers'):,}. "
        f"Top game: {h.get('top_game')}. Prime hours UTC: {h.get('prime_hours_utc')}. "
        f"Cover: performance diagnosis, 3 schedule wins, content mix suggestion, "
        f"discoverability moves, 90-day plan. Warm, concrete, no fluff."
    )


def _pitch_prompt(h: dict[str, Any]) -> str:
    return (
        f"Write a 120-word pitch to the Twitch streamer {h.get('display_name')}. "
        f"Open with 1 specific observation from their stats (e.g. peak/avg ratio or prime hours). "
        f"Offer the attached free growth report. Soft CTA for the $29/mo live dashboard at "
        f"{_cfg.dashboard_url()}. No emojis. Sign-off: 'Ominvo Stream Analytics'."
    )


def _render_pdf(streamer_id: str, h: dict[str, Any], prose: str) -> Path:
    path = REPORT_DIR / f"{streamer_id}.pdf"
    doc = SimpleDocTemplate(str(path), pagesize=LETTER, title=f"Growth Report — {h.get('display_name')}")
    styles = getSampleStyleSheet()
    story: list[Any] = [
        Paragraph(f"Growth Report — {h.get('display_name')}", styles["Title"]),
        Spacer(1, 12),
        Paragraph(
            f"<b>Followers:</b> {h.get('followers'):,} &nbsp;&nbsp; "
            f"<b>Avg viewers (30d):</b> {h.get('avg_viewers'):.0f} &nbsp;&nbsp; "
            f"<b>Peak:</b> {h.get('peak_viewers'):,}",
            styles["Normal"],
        ),
        Spacer(1, 6),
        Paragraph(f"<b>Top game:</b> {h.get('top_game')} &nbsp;&nbsp; "
                  f"<b>Prime hours (UTC):</b> {h.get('prime_hours_utc')}", styles["Normal"]),
        Spacer(1, 18),
    ]
    for para in prose.split("\n\n"):
        story.append(Paragraph(para.strip() or "&nbsp;", styles["BodyText"]))
        story.append(Spacer(1, 6))

    story.append(Spacer(1, 12))
    story.append(Paragraph("<b>Immediate action items</b>", styles["Heading3"]))
    for item in h.get("action_items", []):
        story.append(Paragraph(f"• {item}", styles["BodyText"]))

    doc.build(story)
    return path
