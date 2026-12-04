"""Adobe Stock contributor uploader. API STUB — implement when the
contributor account is approved (5–10 day lead time).

Reference: https://developer.adobe.com/stock/contributor-portal/

Expected flow (once API keys land):
  1. OAuth / API-key handshake using BOT13_ADOBE_STOCK_API_KEY.
  2. POST image bytes + metadata (title, keywords, category).
  3. Receive marketplace_id, write it to bot13_uploads.
"""
from __future__ import annotations

from src.config import has_adobe, upload_live
from ._base import UploadResult


def upload(image_row: dict) -> UploadResult:
    if not upload_live():
        return UploadResult(ok=True, dry_run=True, marketplace_id="DRY-ADOBE",
                            platform_url="(dry-run — upload_live=false)")
    if not has_adobe():
        return UploadResult(ok=False, error="missing_credentials:BOT13_ADOBE_STOCK_*")
    raise NotImplementedError("Adobe Stock contributor API not implemented yet")
