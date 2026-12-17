"""Nightly social-token health check (03:30 UTC).

1. Pull accounts whose current_expires_at < now() + 7 days.
2. For each, call the platform's refresh entry point.
3. On failure, telegram alert; always append a row to social_token_rotations.
4. Write a markdown report to /reports/social_health_YYYY-MM-DD.md.
"""
from __future__ import annotations

import os
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

# Allow running from repo root: `python -m scripts.social_token_health_nightly`
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from shared.social import db as social_db  # noqa: E402
from shared.social.token_refresh import REFRESHERS  # noqa: E402
from shared.telegram import send_message  # noqa: E402


REPORTS_DIR = ROOT / "reports"


def _mask_err(msg: str) -> str:
    return msg.replace("\n", " ")[:300]


def _run() -> int:
    due = social_db.accounts_needing_refresh(window_hours=168)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    results: list[dict] = []
    fail_count = 0

    for row in due:
        bot_id = row["bot_id"]
        platform = row["platform"]
        old_exp = row.get("current_expires_at")
        fn = REFRESHERS.get(platform)
        if not fn:
            results.append({"bot_id": bot_id, "platform": platform,
                            "status": "skipped", "reason": "no refresher"})
            continue
        try:
            out = fn(bot_id)
            new_exp = None
            if isinstance(out, dict) and out.get("expires_in"):
                new_exp = datetime.now(timezone.utc).fromtimestamp(
                    datetime.now(timezone.utc).timestamp() + int(out["expires_in"])
                )
            social_db.log_token_rotation(
                bot_id=bot_id, platform=platform,
                account_id=row.get("account_id"),
                rotation_type="scheduled",
                old_expires_at=old_exp, new_expires_at=new_exp,
                success=True, error=None,
            )
            results.append({"bot_id": bot_id, "platform": platform,
                            "status": "refreshed"})
        except Exception as e:  # noqa: BLE001
            fail_count += 1
            err = f"{type(e).__name__}: {e}"
            social_db.log_token_rotation(
                bot_id=bot_id, platform=platform,
                account_id=row.get("account_id"),
                rotation_type="scheduled",
                old_expires_at=old_exp, new_expires_at=None,
                success=False, error=_mask_err(err),
            )
            results.append({"bot_id": bot_id, "platform": platform,
                            "status": "failed", "error": _mask_err(err)})
            try:
                send_message(
                    f"⚠️ social token refresh FAILED\n"
                    f"bot={bot_id} platform={platform}\n"
                    f"err: {_mask_err(err)}"
                )
            except Exception:
                traceback.print_exc()

    REPORTS_DIR.mkdir(exist_ok=True)
    report = REPORTS_DIR / f"social_health_{today}.md"
    lines = [
        f"# Social token health — {today}",
        "",
        f"- due for refresh: {len(due)}",
        f"- failed: {fail_count}",
        "",
        "| bot | platform | status | error |",
        "|-----|----------|--------|-------|",
    ]
    for r in results:
        lines.append(
            f"| {r['bot_id']} | {r['platform']} | {r['status']} | "
            f"{r.get('error') or r.get('reason','')} |"
        )
    report.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"report: {report}")
    return 0 if fail_count == 0 else 1


if __name__ == "__main__":
    sys.exit(_run())
