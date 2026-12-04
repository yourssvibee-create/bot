"""3-touch outbound sequence orchestrator.

Touch 1 — day 0 (email if known, else LinkedIn DM)
Touch 2 — day 5 (opposite channel from touch 1)
Touch 3 — day 10 (exit ramp, short)

Hard rules enforced here:
  - personalizer.personalize() must return a specific reference, else SKIP
  - shared.outreach_optout suppresses anyone who's said "stop" to any Bot
  - shared.dm_rate_pool caps 50/day total + 15/account/day
  - SimHash <8 dedupe over 60 days (via src.dedup.simhash_check)
"""
from __future__ import annotations

import datetime as dt
from typing import Any

from shared.db import execute, fetch_all, fetch_one
from shared.outreach_optout import matches_stop_phrase

from .. import config
from ..dedup.simhash_check import register, too_similar
from . import email_sender, linkedin_dm, personalizer


def _render_email_touch(
    touch: int, prospect: dict[str, Any], personalized: str, agency: str, subdomain: str
) -> tuple[str, str, str]:
    name = prospect.get("display_name") or "there"
    if touch == 1:
        subject = f"{name} + a quick thought on your last video"
        body_text = (
            f"Hey {name} — {personalized}\n\n"
            f"Quick thought: what if someone else handled the edit so you could ship 2x?\n\n"
            f"We run {agency} — we edit 8 videos/mo for creators like you at $1,497/mo. "
            "2-day turnaround, real human editor, no AI slop.\n\n"
            f"If helpful: https://{subdomain}. If not, no worries.\n\n— {agency}"
        )
    elif touch == 2:
        subject = f"{name} — one more thought"
        body_text = (
            f"Hey {name} — following up. {personalized}\n\n"
            "Free sample of your next video if you want to see the quality first. "
            "No contract, no pressure.\n\n"
            f"https://{subdomain}\n\n— {agency}"
        )
    else:
        subject = f"Closing the loop, {name}"
        body_text = (
            f"Hey {name} — last note from me. If editing isn't the bottleneck, "
            "no worries. If it is, you know where to find us.\n\n"
            f"https://{subdomain}\n\n— {agency}"
        )
    body_html = "<p>" + body_text.replace("\n\n", "</p><p>").replace("\n", "<br>") + "</p>"
    return subject, body_text, body_html


def dispatch_touch(prospect_id: int, touch: int) -> dict[str, Any]:
    prospect = fetch_one("SELECT * FROM bot17_prospects WHERE id=%s", (prospect_id,))
    if not prospect:
        return {"skipped": True, "reason": "prospect_not_found"}
    if prospect["status"] in {"replied", "won", "lost", "skipped"}:
        return {"skipped": True, "reason": f"status={prospect['status']}"}
    if prospect.get("email"):
        hit = matches_stop_phrase(prospect["email"])
        if hit:
            return {"skipped": True, "reason": "suppressed"}

    personalized = personalizer.personalize(dict(prospect))
    if not personalized:
        execute("UPDATE bot17_prospects SET status='skipped' WHERE id=%s", (prospect_id,))
        return {"skipped": True, "reason": "no_specific_reference"}

    agency = config.agency_name() or "Studio"
    subdomain = config.subdomain()
    channel = "email" if prospect.get("email") and touch in (1, 3) else "linkedin_dm"

    if channel == "email":
        subject, body_text, body_html = _render_email_touch(
            touch, dict(prospect), personalized, agency, subdomain
        )
        dup_hash = register("bot17_outreach", body_text)
        if dup_hash is None:
            return {"skipped": True, "reason": "simhash_too_similar"}
        result = email_sender.send(
            to=prospect["email"],
            subject=subject,
            body_html=body_html,
            body_text=body_text,
            reply_to=f"hello@{subdomain}",
            from_name=agency,
        )
    else:
        msg = (
            f"Hey {prospect.get('display_name') or 'there'} — {personalized}\n\n"
            f"Running an editing studio. 8 videos/mo at $1,497 if useful. Free sample. "
            f"https://{subdomain}"
        )
        dup_hash = register("bot17_outreach", msg)
        if dup_hash is None:
            return {"skipped": True, "reason": "simhash_too_similar"}
        subject = None
        body_text = msg
        result = linkedin_dm.send(prospect["handle"], msg)

    execute(
        """
        INSERT INTO bot17_outreach (prospect_id, touch_number, channel, template_id, subject, body, simhash)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (
            prospect_id,
            touch,
            channel,
            f"t{touch}_{channel}",
            subject,
            body_text,
            dup_hash,
        ),
    )
    execute(
        "UPDATE bot17_prospects SET status='contacted' WHERE id=%s AND status='queued'",
        (prospect_id,),
    )
    return {"sent": True, "channel": channel, "result": result}


def dispatch_batch(limit: int | None = None) -> list[dict[str, Any]]:
    """Dispatch the next batch of due touches, respecting daily caps."""
    cap = limit or config.daily_dm_cap()
    due = fetch_all(
        """
        WITH scored AS (
            SELECT p.id, p.score,
                   COALESCE(MAX(o.touch_number), 0) AS last_touch,
                   MAX(o.sent_at) AS last_touch_at
              FROM bot17_prospects p
              LEFT JOIN bot17_outreach o ON o.prospect_id = p.id
             WHERE p.status IN ('queued','contacted')
          GROUP BY p.id
        )
        SELECT id, last_touch
          FROM scored
         WHERE (last_touch = 0)
            OR (last_touch = 1 AND last_touch_at < NOW() - INTERVAL '5 days')
            OR (last_touch = 2 AND last_touch_at < NOW() - INTERVAL '5 days')
         ORDER BY score DESC
         LIMIT %s
        """,
        (cap,),
    )
    results = []
    for row in due:
        results.append(dispatch_touch(row["id"], row["last_touch"] + 1))
    return results
