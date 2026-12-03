"""Daily royalty reconciliation.

AudioJungle/Pond5 don't expose public sales APIs → leave as pending. Gumroad has a
clean API; Bandcamp has a JSON stats endpoint. Only poll what we can.
"""
from __future__ import annotations

from datetime import date
from typing import Any

import httpx

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot20.royalties")


def poll_royalties() -> dict[str, int]:
    gum = _poll_gumroad()
    bc = _poll_bandcamp()
    return {"gumroad": gum, "bandcamp": bc}


def _poll_gumroad() -> int:
    if not _cfg.has_gumroad():
        return 0
    token = _cfg.get("BOT20_GUMROAD_TOKEN", required=True)
    uploads = fetch_all(
        "SELECT id, external_id FROM bot20_uploads WHERE marketplace = 'gumroad' AND status = 'live'"
    )
    synced = 0
    for u in uploads:
        try:
            r = httpx.get(
                f"https://api.gumroad.com/v2/sales",
                params={"access_token": token, "product_id": u["external_id"]},
                timeout=30,
            )
            r.raise_for_status()
        except Exception as e:  # noqa: BLE001
            log.warning("gumroad poll failed %s: %s", u["external_id"], e)
            continue
        sales = r.json().get("sales") or []
        totals: dict[date, dict[str, int]] = {}
        for s in sales:
            day = _day(s.get("created_at"))
            if not day:
                continue
            t = totals.setdefault(day, {"sales": 0, "gross": 0, "net": 0})
            t["sales"] += 1
            t["gross"] += int(s.get("price") or 0)
            t["net"] += int(s.get("paid_cents") or s.get("price") or 0)
        for day, t in totals.items():
            execute(
                """
                INSERT INTO bot20_royalties (upload_id, day, sales, gross_cents, net_cents)
                VALUES (%s, %s, %s, %s, %s)
                ON CONFLICT (upload_id, day) DO UPDATE SET sales = EXCLUDED.sales,
                                                            gross_cents = EXCLUDED.gross_cents,
                                                            net_cents = EXCLUDED.net_cents
                """,
                (u["id"], day, t["sales"], t["gross"], t["net"]),
            )
            synced += 1
    return synced


def _poll_bandcamp() -> int:
    if not _cfg.has_bandcamp():
        return 0
    # Bandcamp's partner API is contributor-gated; skeleton only.
    log.debug("bandcamp royalty poll not implemented (contributor API gated)")
    return 0


def _day(iso: Any) -> date | None:
    if not iso:
        return None
    try:
        return date.fromisoformat(str(iso)[:10])
    except ValueError:
        return None
