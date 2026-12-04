"""Payoneer transfer (fallback rail when freelancer refuses Wise)."""
from __future__ import annotations

from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

from .. import config

PAYONEER_BASE = "https://api.payoneer.com"


def _headers() -> dict[str, str]:
    key = config.get("BOT17_PAYONEER_API_KEY", required=True)
    return {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=2, max=20))
def transfer(*, payee_id: str, amount_usd: float, reference: str) -> dict[str, Any]:
    if config.dry_run():
        return {"dry_run": True, "payee": payee_id, "amount": amount_usd, "reference": reference}
    config.assert_payout_ok()
    r = httpx.post(
        f"{PAYONEER_BASE}/v2/programs/payouts",
        headers=_headers(),
        json={
            "payee_id": payee_id,
            "amount": amount_usd,
            "currency": "USD",
            "client_reference_id": reference,
            "description": reference[:80],
        },
        timeout=30,
    )
    r.raise_for_status()
    return r.json()
