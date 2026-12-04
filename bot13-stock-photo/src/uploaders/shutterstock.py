"""Shutterstock contributor uploader. API STUB.

Reference: https://api-reference.shutterstock.com/#contributor
"""
from __future__ import annotations

from src.config import has_shutterstock, upload_live
from ._base import UploadResult


def upload(image_row: dict) -> UploadResult:
    if not upload_live():
        return UploadResult(ok=True, dry_run=True, marketplace_id="DRY-SSTK",
                            platform_url="(dry-run — upload_live=false)")
    if not has_shutterstock():
        return UploadResult(ok=False, error="missing_credentials:BOT13_SHUTTERSTOCK_*")
    raise NotImplementedError("Shutterstock contributor API not implemented yet")
