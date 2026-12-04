"""Google Drive folder creation + client-view sharing."""
from __future__ import annotations

import json
from typing import Any

from .. import config


def _service() -> Any:
    """Build the Drive service lazily so tests don't require google creds."""
    from google.oauth2 import service_account
    from googleapiclient.discovery import build

    raw = config.get("BOT17_GDRIVE_SERVICE_ACCOUNT_JSON", required=True)
    creds = service_account.Credentials.from_service_account_info(
        json.loads(raw), scopes=["https://www.googleapis.com/auth/drive"]
    )
    return build("drive", "v3", credentials=creds, cache_discovery=False)


def create_order_folder(order_id: int, client_email: str) -> dict[str, Any]:
    """Create `Order-{order_id}` under BOT17_GDRIVE_PARENT_FOLDER_ID.

    Returns {"id": folder_id, "webViewLink": url, "dry_run": bool}.
    """
    if config.dry_run() or not config.has_gdrive():
        return {"dry_run": True, "id": f"dryrun-order-{order_id}", "webViewLink": None}
    parent = config.get("BOT17_GDRIVE_PARENT_FOLDER_ID", required=True)
    svc = _service()
    folder = svc.files().create(
        body={
            "name": f"Order-{order_id}",
            "mimeType": "application/vnd.google-apps.folder",
            "parents": [parent],
        },
        fields="id,webViewLink",
    ).execute()
    # Share as reader with the client
    svc.permissions().create(
        fileId=folder["id"],
        body={"type": "user", "role": "reader", "emailAddress": client_email},
        sendNotificationEmail=False,
    ).execute()
    return folder
