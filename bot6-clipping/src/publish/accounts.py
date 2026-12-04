"""Registry of Bot 6's 12 posting accounts.

Loads `AccountIdentity` rows from `bot6_accounts` so the orchestrator,
dispatcher, and metrics poller never hand-construct them — keeping the
(brand, platform, handle) tuple as the single source of truth and
preventing a stray caller from pointing a publish at the wrong account.

The 12 accounts are:
    viralclips @ (youtube | tiktok | instagram | facebook)
    gta6vault  @ (youtube | tiktok | instagram | facebook)
    controversies @ (youtube | tiktok | instagram | facebook)

Each is backed by its own Gmail hosting that brand's 4 platform logins
(viralclips@ominvo.com, gta6vault@ominvo.com, hottakes@ominvo.com).
The Gmail itself isn't stored here — only the resulting per-platform
handle. Secrets for each account live under BOT6_{BRAND}_{PLATFORM}_*
env vars resolved by src.publish.account_context.use_account.
"""
from __future__ import annotations

from typing import Optional

from shared.db import fetch_all, fetch_one
from shared.logging import get_logger

from ..brands import BRANDS, Brand
from .account_context import AccountIdentity

log = get_logger("bot6.publish.accounts")

PLATFORMS: tuple[str, ...] = ("youtube", "tiktok", "instagram", "facebook")
EXPECTED_ACCOUNT_COUNT = len(BRANDS) * len(PLATFORMS)   # 12


async def resolve(brand: Brand, platform: str) -> Optional[AccountIdentity]:
    """Return the identity for one (brand, platform), or None if the row
    isn't provisioned yet. Caller treats None as 'skip this publish'."""
    row = await fetch_one(
        """
        SELECT handle
          FROM bot6_accounts
         WHERE brand = %s AND platform = %s AND status = 'active'
         LIMIT 1
        """,
        (brand, platform),
    )
    if not row:
        return None
    return AccountIdentity(brand=brand, platform=platform, handle=row["handle"])


async def all_identities() -> list[AccountIdentity]:
    """Load every active account. Order is deterministic for logging."""
    rows = await fetch_all(
        """
        SELECT brand, platform, handle
          FROM bot6_accounts
         WHERE status = 'active'
         ORDER BY brand, platform
        """,
    )
    out: list[AccountIdentity] = []
    for r in rows:
        b = r["brand"]
        if b not in BRANDS:
            log.warning("accounts_registry_unknown_brand brand=%s handle=%s", b, r["handle"])
            continue
        out.append(AccountIdentity(brand=b, platform=r["platform"], handle=r["handle"]))
    return out


async def audit() -> dict:
    """Diagnostic: how many of the 12 slots are filled. The orchestrator
    runs this on boot so a missing account fails loudly instead of
    silently dropping that platform."""
    ids = await all_identities()
    filled = {(i.brand, i.platform) for i in ids}
    expected = {(b, p) for b in BRANDS for p in PLATFORMS}
    missing = sorted(expected - filled)
    return {
        "expected": EXPECTED_ACCOUNT_COUNT,
        "present": len(filled),
        "missing": [f"{b}/{p}" for b, p in missing],
    }
