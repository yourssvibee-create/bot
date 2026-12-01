"""Supplier fallback chain: CJ → Printify → Zendrop → AliExpress.

Returns the first match whose ship_eta ≤ BOT4_MAX_SHIP_ETA_DAYS AND stock > 0.
Also persists the full match ladder to bot4_suppliers so retries can switch.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from shared.db import execute
from shared.logging import get_logger

from src import config as _cfg
from . import cj, printify, zendrop, aliexpress

log = get_logger("bot4.suppliers.matcher")


@dataclass
class SupplierMatch:
    provider: str
    provider_product_id: str
    unit_cost: float
    ship_eta_days: int
    stock_qty: int
    warehouse: str | None = None


def _normalize(matches: list[Any], provider: str) -> list[SupplierMatch]:
    out: list[SupplierMatch] = []
    for m in matches:
        out.append(SupplierMatch(
            provider=provider,
            provider_product_id=getattr(m, "pid", None) or getattr(m, "product_id", ""),
            unit_cost=float(getattr(m, "unit_cost", 0) or 0),
            ship_eta_days=int(getattr(m, "ship_eta_days", 14)),
            stock_qty=int(getattr(m, "stock_qty", 1)),
            warehouse=getattr(m, "warehouse", None),
        ))
    return out


def match_supplier(query: str, product_id: str | None = None) -> SupplierMatch | None:
    """Try CJ → Printify → Zendrop → AliExpress. Persist ladder to bot4_suppliers."""
    max_eta = _cfg.max_ship_eta_days()
    chain: list[tuple[str, list[SupplierMatch]]] = [
        ("cj", _normalize(cj.search(query), "cj")),
        ("printify", _normalize(printify.search(query), "printify")),
        ("zendrop", _normalize(zendrop.search(query), "zendrop")),
        ("aliexpress", _normalize(aliexpress.search(query), "aliexpress")),
    ]
    winner: SupplierMatch | None = None
    for preference, (_, ms) in enumerate(chain, start=1):
        for m in ms:
            if product_id:
                execute(
                    """
                    INSERT INTO bot4_suppliers
                      (product_id, provider, provider_product_id, warehouse, unit_cost,
                       ship_eta_days, stock_qty, preference)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (product_id, provider) DO UPDATE
                      SET unit_cost = EXCLUDED.unit_cost,
                          ship_eta_days = EXCLUDED.ship_eta_days,
                          stock_qty = EXCLUDED.stock_qty,
                          last_checked_at = NOW()
                    """,
                    (product_id, m.provider, m.provider_product_id, m.warehouse, m.unit_cost,
                     m.ship_eta_days, m.stock_qty, preference),
                )
            if winner is None and m.stock_qty > 0 and m.ship_eta_days <= max_eta:
                winner = m
    if winner:
        log.info("matcher pick=%s cost=%.2f eta=%dd", winner.provider, winner.unit_cost, winner.ship_eta_days)
    else:
        log.info("matcher no viable supplier for %s", query[:60])
    return winner
