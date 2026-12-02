"""Common uploader contract."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass
class UploadResult:
    ok: bool
    dry_run: bool = False
    marketplace_id: str | None = None
    platform_url: str | None = None
    error: str | None = None


class UploaderStub(Protocol):
    def upload(self, image_row: dict) -> UploadResult: ...
