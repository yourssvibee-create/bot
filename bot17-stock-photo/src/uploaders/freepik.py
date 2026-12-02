"""Freepik contributor uploader. API STUB.

Reference: https://www.freepik.com/contributors
"""
from __future__ import annotations

from src.config import has_freepik, upload_live
from ._base import UploadResult


def upload(image_row: dict) -> UploadResult:
    if not upload_live():
        return UploadResult(ok=True, dry_run=True, marketplace_id="DRY-FPK",
                            platform_url="(dry-run — upload_live=false)")
    if not has_freepik():
        return UploadResult(ok=False, error="missing_credentials:BOT17_FREEPIK_API_KEY")
    raise NotImplementedError("Freepik contributor API not implemented yet")
