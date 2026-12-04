"""Onboarding form fetcher.

Form of choice: a Google Form with 4 required fields (brand_context,
raw_assets_drive_link, style_refs_urls, brand_guide_pdf). Form submissions
are pulled via the Google Sheets API (form responses sheet).

This module reads the response sheet, matches rows to orders by email,
and fills bot17_briefs.brand_context / raw_assets_drive_link / style_refs.
"""
from __future__ import annotations

from typing import Any

from shared.db import execute, fetch_all

RESPONSE_SHEET_TAB = "Form Responses 1"


def pending_orders() -> list[dict[str, Any]]:
    """Orders that have no brief row yet."""
    return fetch_all(
        """
        SELECT o.id, o.client_email
          FROM bot17_orders o
     LEFT JOIN bot17_briefs b ON b.order_id = o.id
         WHERE o.status = 'new'
           AND b.id IS NULL
         ORDER BY o.created_at ASC
        """
    )


def record_response(order_id: int, response: dict[str, Any]) -> None:
    """Insert bot17_briefs row with the operator-supplied onboarding response."""
    execute(
        """
        INSERT INTO bot17_briefs (order_id, brand_context, raw_assets_drive_link, style_refs)
        VALUES (%s, %s, %s, %s)
        ON CONFLICT (order_id) DO UPDATE
          SET brand_context = EXCLUDED.brand_context,
              raw_assets_drive_link = EXCLUDED.raw_assets_drive_link,
              style_refs = EXCLUDED.style_refs,
              generated_at = NOW()
        """,
        (
            order_id,
            response.get("brand_context"),
            response.get("raw_assets_drive_link"),
            response.get("style_refs"),
        ),
    )
    execute("UPDATE bot17_orders SET status='briefed' WHERE id=%s", (order_id,))
