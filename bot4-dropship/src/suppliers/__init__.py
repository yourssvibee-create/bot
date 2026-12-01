"""Supplier matching with fallback chain: CJ → Printify → Zendrop → AliExpress."""
from .matcher import match_supplier, SupplierMatch
from . import cj, printify, zendrop, aliexpress  # noqa: F401

__all__ = ["match_supplier", "SupplierMatch"]
