"""Pond5 contributor uploader. FTP STUB.

Pond5 uses FTP, not REST. Fill in once BOT13_POND5_FTP_USER/PASS land.
Reference: https://www.pond5.com/artist/contributor-help
"""
from __future__ import annotations

from src.config import has_pond5, upload_live
from ._base import UploadResult


def upload(image_row: dict) -> UploadResult:
    if not upload_live():
        return UploadResult(ok=True, dry_run=True, marketplace_id="DRY-P5",
                            platform_url="(dry-run — upload_live=false)")
    if not has_pond5():
        return UploadResult(ok=False, error="missing_credentials:BOT13_POND5_FTP_*")
    raise NotImplementedError("Pond5 FTP uploader not implemented yet")
