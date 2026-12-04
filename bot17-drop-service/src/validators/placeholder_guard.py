"""Refuse `*_LIVE=true` while any env var still holds a placeholder.

Called from orchestrator.py BEFORE any live dispatch runs.
"""
from __future__ import annotations

import os

PLACEHOLDER_TOKENS = ("TODO_", "YOUR_", "REPLACE_", "PLACEHOLDER", "<", "changeme")

REQUIRED_WHEN_LISTING_LIVE = (
    "BOT17_STRIPE_PRICE_IDS_JSON",
    "BOT17_STRIPE_WEBHOOK_SECRET",
    "BOT17_APOLLO_API_KEY",
    "BOT17_GDRIVE_SERVICE_ACCOUNT_JSON",
    "BOT17_GDRIVE_PARENT_FOLDER_ID",
    "BOT17_AGENCY_NAME",
    "RESEND_API_KEY",
    "DATABASE_URL",
    "TELEGRAM_BOT_TOKEN",
    "TELEGRAM_CHAT_ID",
)

REQUIRED_WHEN_PAYOUT_LIVE = (
    # Either wise or payoneer — handled in assert_* separately.
)


def _is_placeholder(v: str | None) -> bool:
    if v is None or not v.strip():
        return True
    return any(tok in v for tok in PLACEHOLDER_TOKENS)


def check() -> list[str]:
    """Return list of env var names that still hold placeholders. Empty = pass."""
    issues: list[str] = []
    listing_live = (os.environ.get("BOT17_LISTING_LIVE", "false").lower() == "true")
    payout_live = (os.environ.get("BOT17_PAYOUT_LIVE", "false").lower() == "true")
    if listing_live:
        for k in REQUIRED_WHEN_LISTING_LIVE:
            if _is_placeholder(os.environ.get(k)):
                issues.append(k)
    if payout_live:
        wise_ok = not _is_placeholder(os.environ.get("BOT17_WISE_API_KEY"))
        payoneer_ok = not _is_placeholder(os.environ.get("BOT17_PAYONEER_API_KEY"))
        if not (wise_ok or payoneer_ok):
            issues.append("BOT17_WISE_API_KEY_OR_BOT17_PAYONEER_API_KEY")
    return issues


def assert_ok() -> None:
    issues = check()
    if issues:
        raise PermissionError(
            "Refusing to run live: env vars still contain placeholders: " + ", ".join(issues)
        )
