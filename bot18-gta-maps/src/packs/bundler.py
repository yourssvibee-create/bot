"""Bundle the month's top-engagement maps into a Gumroad product."""
from __future__ import annotations

import io
import json
import zipfile
from datetime import date, timedelta
from pathlib import Path

import httpx

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot18.packs")

_GUMROAD = "https://api.gumroad.com/v2"


def build_monthly_pack() -> str | None:
    if not _cfg.has_gumroad():
        log.info("gumroad token missing; skipping pack")
        return None
    today = date.today()
    cutoff = today - timedelta(days=30)
    maps = fetch_all(
        """
        SELECT m.id, m.title, m.json_path FROM bot18_maps m
        LEFT JOIN bot18_pitches p ON p.map_id = m.id
        WHERE m.status = 'uploaded' AND m.uploaded_at >= %s
        GROUP BY m.id
        ORDER BY COUNT(p.id) DESC, m.uploaded_at DESC LIMIT 10
        """,
        (cutoff,),
    )
    if not maps:
        return None

    title = f"Ominvo GTA Race Pack — {today:%b %Y}"
    pack_row = fetch_one(
        """
        INSERT INTO bot18_packs (title, description, map_ids_jsonb, price_cents)
        VALUES (%s, %s, %s::jsonb, 999)
        RETURNING id
        """,
        (
            title,
            f"{len(maps)} hand-selected custom GTA 5 races. One-click Content Creator import.",
            json.dumps({"map_ids": [str(m["id"]) for m in maps]}),
        ),
    )
    pack_id = str(pack_row["id"]) if pack_row else None
    if not pack_id:
        return None

    zip_bytes = _bundle(maps)
    try:
        token = _cfg.get("BOT18_GUMROAD_TOKEN", required=True)
        create = httpx.post(
            f"{_GUMROAD}/products",
            params={"access_token": token},
            data={
                "name": title,
                "price": 999,
                "description": f"{len(maps)} custom GTA 5 races.",
            },
            timeout=30,
        )
        create.raise_for_status()
        product = (create.json().get("product") or {})
        product_id = product.get("id")
        httpx.put(
            f"{_GUMROAD}/products/{product_id}",
            params={"access_token": token},
            files={"file": (f"{title}.zip", zip_bytes, "application/zip")},
            timeout=120,
        ).raise_for_status()
        httpx.put(
            f"{_GUMROAD}/products/{product_id}/enable",
            params={"access_token": token},
            timeout=30,
        ).raise_for_status()
        external_url = product.get("short_url")
    except Exception as e:  # noqa: BLE001
        log.error("gumroad pack upload failed: %s", e)
        return None

    execute(
        "UPDATE bot18_packs SET gumroad_product_id = %s, gumroad_url = %s, status = 'live' WHERE id = %s",
        (str(product_id), external_url, pack_id),
    )
    return pack_id


def _bundle(maps: list[dict]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for m in maps:
            path = Path(m["json_path"]) if m.get("json_path") else None
            if path and path.exists():
                zf.write(str(path), arcname=path.name)
    return buf.getvalue()
