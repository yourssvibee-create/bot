"""Pond5 contributor FTP upload — Pond5 accepts stock via SFTP batch drops."""
from __future__ import annotations

from ftplib import FTP, error_perm
from pathlib import Path

from shared.db import execute, fetch_one
from shared.logging import get_logger

from src import config as _cfg

log = get_logger("bot16.upload.pond5")


def upload_to_pond5(track_id: str) -> bool:
    if not _cfg.upload_live():
        log.info("upload_live=false; skipping pond5 %s", track_id)
        return False
    if not _cfg.has_pond5():
        log.warning("pond5 ftp creds missing")
        return False

    row = fetch_one(
        "SELECT audio_path, title FROM bot16_tracks WHERE id = %s",
        (track_id,),
    )
    if not row:
        return False
    audio = Path(row["audio_path"]) if row.get("audio_path") else None
    if not audio or not audio.exists():
        return False

    host = _cfg.get("BOT16_POND5_FTP_HOST") or "ftp.pond5.com"
    user = _cfg.get("BOT16_POND5_FTP_USER", required=True)
    pw = _cfg.get("BOT16_POND5_FTP_PASS", required=True)

    remote_name = audio.name
    try:
        with FTP(host, user, pw, timeout=60) as ftp:
            with audio.open("rb") as fh:
                ftp.storbinary(f"STOR {remote_name}", fh)
    except error_perm as e:
        log.error("pond5 perm error %s: %s", remote_name, e)
        return False
    except Exception as e:  # noqa: BLE001
        log.error("pond5 ftp upload failed %s: %s", remote_name, e)
        return False

    execute(
        """
        INSERT INTO bot16_uploads (track_id, marketplace, external_id, status)
        VALUES (%s, 'pond5', %s, 'pending')
        """,
        (track_id, remote_name),
    )
    return True
