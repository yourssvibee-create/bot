"""Wise Business API transfer.

Primary payout rail. Honored only when BOT17_PAYOUT_LIVE=true AND the
Telegram batch approval card has been tapped.
"""
from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .. import config

WISE_BASE = "https://api.transferwise.com"


def _headers() -> dict[str, str]:
    key = config.get("BOT17_WISE_API_KEY", required=True)
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=20))
def _get(path: str) -> Any:
    r = httpx.get(f"{WISE_BASE}{path}", headers=_headers(), timeout=30)
    r.raise_for_status()
    return r.json()


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=20))
def _post(path: str, body: dict) -> Any:
    r = httpx.post(f"{WISE_BASE}{path}", headers=_headers(), json=body, timeout=30)
    r.raise_for_status()
    return r.json()


def transfer(*, recipient_id: str, amount_usd: float, reference: str) -> dict[str, Any]:
    """Create a USD transfer to a saved Wise recipient.

    Returns the Wise transfer object (includes id) or {"dry_run": True}.
    """
    if config.dry_run():
        return {"dry_run": True, "recipient": recipient_id, "amount": amount_usd, "reference": reference}
    config.assert_payout_ok()
    profile_id = config.get("BOT17_WISE_PROFILE_ID") or _get("/v1/profiles")[0]["id"]
    quote = _post(
        f"/v2/quotes",
        {
            "sourceCurrency": "USD",
            "targetCurrency": "USD",
            "sourceAmount": amount_usd,
            "profile": profile_id,
            "payOut": "BALANCE",
        },
    )
    transfer_obj = _post(
        "/v1/transfers",
        {
            "targetAccount": int(recipient_id),
            "quoteUuid": quote["id"],
            "customerTransactionId": reference,
            "details": {"reference": reference[:20]},
        },
    )
    _post(
        f"/v3/profiles/{profile_id}/transfers/{transfer_obj['id']}/payments",
        {"type": "BALANCE"},
    )
    return transfer_obj
