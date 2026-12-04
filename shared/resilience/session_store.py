"""Encrypted session cookie store, per-account, Supabase-backed.

AES-GCM with a key derived from `BOT11_SESSION_ENC_KEY` (32-byte random,
base64 or hex). Nonce is random per write, packed as `nonce || ciphertext`
and stored as hex in `bot11_sessions.session_cookies_encrypted`.
"""
from __future__ import annotations

import base64
import binascii
import json
import os
from datetime import datetime, timezone
from typing import Any, Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

from ..config import get
from ..db import execute, fetch_one
from ..logging import get_logger

log = get_logger("resilience.session_store")

_NONCE_BYTES = 12


def _load_key() -> bytes:
    raw = get("BOT11_SESSION_ENC_KEY", required=True) or ""
    raw = raw.strip()
    # Accept hex or base64. 32 raw bytes required.
    try:
        if len(raw) == 64:
            return binascii.unhexlify(raw)
        key = base64.b64decode(raw, validate=True)
        if len(key) != 32:
            raise ValueError
        return key
    except Exception:
        raise RuntimeError(
            "BOT11_SESSION_ENC_KEY must decode to 32 raw bytes (hex-64 or base64)."
        )


def _aesgcm() -> AESGCM:
    return AESGCM(_load_key())


def save(account_id: str, cookies: dict[str, Any], *, expires_at: Optional[datetime] = None) -> None:
    aes = _aesgcm()
    nonce = os.urandom(_NONCE_BYTES)
    pt = json.dumps(cookies, separators=(",", ":"), sort_keys=True).encode("utf-8")
    ct = aes.encrypt(nonce, pt, associated_data=account_id.encode("utf-8"))
    blob = (nonce + ct).hex()
    execute(
        """
        INSERT INTO bot11_sessions
            (account_id, session_cookies_encrypted, last_validated_at, expires_at)
        VALUES (%s, %s, NOW(), %s)
        ON CONFLICT (id) DO NOTHING
        """,
        (account_id, blob, expires_at),
    )
    log.info("session.saved account=%s bytes=%d", account_id, len(pt))


def load(account_id: str) -> Optional[dict[str, Any]]:
    row = fetch_one(
        """
        SELECT session_cookies_encrypted, expires_at
        FROM bot11_sessions
        WHERE account_id = %s
        ORDER BY last_validated_at DESC
        LIMIT 1
        """,
        (account_id,),
    )
    if not row:
        return None
    expires = row.get("expires_at")
    if expires and expires < datetime.now(timezone.utc):
        log.info("session.expired account=%s expires_at=%s", account_id, expires)
        return None
    try:
        raw = binascii.unhexlify(row["session_cookies_encrypted"])
        nonce, ct = raw[:_NONCE_BYTES], raw[_NONCE_BYTES:]
        pt = _aesgcm().decrypt(nonce, ct, associated_data=account_id.encode("utf-8"))
        return json.loads(pt.decode("utf-8"))
    except Exception as e:
        log.warning("session.decrypt_failed account=%s err=%s", account_id, e)
        return None


def invalidate(account_id: str) -> None:
    execute("DELETE FROM bot11_sessions WHERE account_id = %s", (account_id,))
    log.info("session.invalidated account=%s", account_id)
