"""Marketplace uploaders.

Public surface:
  from src.uploaders import PLATFORMS, dispatch_all, check_daily_cap

Each platform module exports `upload(image_row) -> UploadResult`. The
API-side implementations are intentionally stubbed (NotImplementedError)
and will be filled once contributor accounts are approved.
"""
from __future__ import annotations

from ._base import UploadResult, UploaderStub
from . import adobe, shutterstock, freepik, pond5
from .rate import check_daily_cap, record_dispatch

PLATFORMS: dict[str, UploaderStub] = {
    "adobe":        adobe,
    "shutterstock": shutterstock,
    "freepik":      freepik,
    "pond5":        pond5,
}


def dispatch_all(image_row: dict, enabled: list[str] | None = None) -> dict[str, dict]:
    """Try each enabled platform's upload(). Results dict is passed to notify.upload_report."""
    results: dict[str, dict] = {}
    for name, mod in PLATFORMS.items():
        if enabled is not None and name not in enabled:
            continue
        ok_cap, cap_note = check_daily_cap(name)
        if not ok_cap:
            results[name] = {"ok": False, "error": cap_note, "n": 0}
            continue
        try:
            r: UploadResult = mod.upload(image_row)
            results[name] = {
                "ok": r.ok,
                "dry_run": r.dry_run,
                "marketplace_id": r.marketplace_id,
                "platform_url": r.platform_url,
                "error": r.error,
                "n": 1 if r.ok else 0,
            }
            if r.ok:
                record_dispatch(name)
        except NotImplementedError as e:
            results[name] = {"ok": False, "error": f"not_implemented: {e}", "n": 0}
        except Exception as e:
            results[name] = {"ok": False, "error": str(e), "n": 0}
    return results


__all__ = ["PLATFORMS", "dispatch_all", "check_daily_cap", "record_dispatch", "UploadResult"]
