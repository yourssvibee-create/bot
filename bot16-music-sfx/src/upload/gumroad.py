"""Gumroad product create — API only, bundle N tracks into one zip."""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import httpx

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.upload.gumroad")


_GUMROAD = "https://api.gumroad.com/v2"


def upload_bundle_to_gumroad(pack_id: str) -> bool:
    if not _cfg.upload_live():
        log.info("upload_live=false; skipping gumroad %s", pack_id)
        return False
    if not _cfg.has_gumroad():
        log.warning("gumroad token missing")
        return False

    pack = fetch_one(
        "SELECT id, title, description, bundle_price_cents, tracks_jsonb FROM bot16_packs WHERE id = %s",
        (pack_id,),
    )
    if not pack:
        return False
    track_ids = (pack.get("tracks_jsonb") or {}).get("tracks") or []
    rows = fetch_all(
        "SELECT title, audio_path FROM bot16_tracks WHERE id = ANY(%s)",
        (track_ids,),
    )

    zip_bytes = _bundle(rows)
    token = _cfg.get("BOT16_GUMROAD_TOKEN", required=True)
    try:
        create = httpx.post(
            f"{_GUMROAD}/products",
            params={"access_token": token},
            data={
                "name": pack["title"],
                "price": pack["bundle_price_cents"],
                "description": pack.get("description") or "",
            },
            timeout=30,
        )
        create.raise_for_status()
        product = (create.json().get("product") or {})
        product_id = product.get("id")

        files = {"file": (f"{pack['title']}.zip", zip_bytes, "application/zip")}
        httpx.put(
            f"{_GUMROAD}/products/{product_id}",
            params={"access_token": token},
            files=files,
            timeout=120,
        ).raise_for_status()

        publish = httpx.put(
            f"{_GUMROAD}/products/{product_id}/enable",
            params={"access_token": token},
            timeout=30,
        )
        publish.raise_for_status()
        external_url = product.get("short_url")
    except Exception as e:  # noqa: BLE001
        log.error("gumroad upload failed %s: %s", pack_id, e)
        return False

    execute(
        """
        INSERT INTO bot16_uploads (pack_id, marketplace, external_id, external_url, status)
        VALUES (%s, 'gumroad', %s, %s, 'live')
        """,
        (pack_id, str(product_id), external_url),
    )
    execute("UPDATE bot16_packs SET status = 'published' WHERE id = %s", (pack_id,))
    return True


def _bundle(rows: list[dict]) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for r in rows:
            path = Path(r["audio_path"]) if r.get("audio_path") else None
            if path and path.exists():
                zf.write(str(path), arcname=path.name)
    return buf.getvalue()
