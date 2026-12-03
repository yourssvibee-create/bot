"""Stripe Connect Express onboarding — creates an Express account for each
new affiliate, generates the one-time onboarding link, stores the account
id. All transfers go to the affiliate's own account; Ominvo never holds
their credentials.
"""
from __future__ import annotations

from typing import Any

from shared.config import get
from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot8.onboard.stripe")


def _client():
    import stripe
    key = get("BOT8_STRIPE_CONNECT_SECRET_KEY", required=True)
    stripe.api_key = key
    return stripe


def create_affiliate(*, prospect_id: str, tracking_code: str, email: str | None = None) -> str:
    """Create a bot8_affiliates row, optionally a Stripe Connect account.
    Returns the affiliate id.
    """
    prospect = fetch_one("SELECT * FROM bot8_prospects WHERE id = %s", (prospect_id,))
    if not prospect:
        raise RuntimeError(f"prospect {prospect_id} not found")
    email = email or prospect.get("email")
    if not email:
        raise RuntimeError(f"prospect {prospect_id} has no email — DM the affiliate for one first")

    row = fetch_one(
        """
        INSERT INTO bot8_affiliates(prospect_id, email, tracking_code, status, onboarded_at)
        VALUES (%s, %s, %s, 'pending_onboarding', NOW())
        ON CONFLICT (email) DO UPDATE SET
          tracking_code = EXCLUDED.tracking_code
        RETURNING id
        """,
        (prospect_id, email, tracking_code),
    )
    affiliate_id = str(row["id"])

    if _cfg.has_stripe_connect():
        try:
            acct = _client().Account.create(
                type="express",
                email=email,
                capabilities={"transfers": {"requested": True}},
                business_type="individual",
                metadata={"affiliate_id": affiliate_id, "tracking_code": tracking_code},
            )
            execute(
                "UPDATE bot8_affiliates SET stripe_connect_account_id = %s WHERE id = %s",
                (acct.id, affiliate_id),
            )
        except Exception as e:  # noqa: BLE001
            log.warning("stripe connect account create failed for %s: %s", affiliate_id, e)
    else:
        log.info("stripe connect creds missing — affiliate %s created without Stripe account", affiliate_id)
    execute("UPDATE bot8_prospects SET status = 'converted' WHERE id = %s", (prospect_id,))
    return affiliate_id


def onboarding_link(affiliate_id: str) -> str:
    """Create a fresh Account Link for the affiliate to finish Stripe
    Connect onboarding. Returns a short-lived URL to share with them.
    """
    aff = fetch_one("SELECT * FROM bot8_affiliates WHERE id = %s", (affiliate_id,))
    if not aff:
        raise RuntimeError(f"affiliate {affiliate_id} not found")
    acct_id = aff.get("stripe_connect_account_id")
    if not acct_id:
        if not _cfg.has_stripe_connect():
            raise RuntimeError("stripe connect creds missing — set BOT8_STRIPE_CONNECT_SECRET_KEY")
        raise RuntimeError(f"affiliate {affiliate_id} has no stripe account — create_affiliate first")
    dash = _cfg.affiliate_dashboard_url().rstrip("/")
    link = _client().AccountLink.create(
        account=acct_id,
        refresh_url=f"{dash}/onboard?aff={affiliate_id}",
        return_url=f"{dash}/dashboard?aff={affiliate_id}",
        type="account_onboarding",
    )
    return link.url


def transfer(*, affiliate_id: str, amount_usd_cents: int, idempotency_key: str, description: str) -> dict[str, Any]:
    """Issue a Stripe Connect transfer. Only call after payout_live() and
    an approved_at stamp on bot8_payouts.
    """
    if not _cfg.payout_live():
        raise PermissionError("BOT8_PAYOUT_LIVE=false")
    aff = fetch_one("SELECT stripe_connect_account_id FROM bot8_affiliates WHERE id = %s", (affiliate_id,))
    if not aff or not aff.get("stripe_connect_account_id"):
        raise RuntimeError(f"affiliate {affiliate_id} has no Stripe Connect account")
    s = _client()
    tx = s.Transfer.create(
        amount=amount_usd_cents,
        currency="usd",
        destination=aff["stripe_connect_account_id"],
        description=description,
        idempotency_key=idempotency_key,
    )
    return {"id": tx.id, "amount": tx.amount, "destination": tx.destination}
