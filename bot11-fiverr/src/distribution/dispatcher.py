"""Picks the right platform module and delegates. Also exposes a
`broadcast()` that posts the same gig across all 5 platforms with
per-platform content + media.
"""
from __future__ import annotations

from typing import Any, Callable
from uuid import UUID

from shared.db import fetch_all
from shared.logging import get_logger

from . import instagram as _ig, linkedin as _li, pinterest as _pi, reddit as _rd, x as _x

log = get_logger("bot11.dispatcher")

PLATFORM_MODULES: dict[str, Any] = {
    "linkedin": _li, "reddit": _rd, "pinterest": _pi, "instagram": _ig, "x": _x,
}


def get_dispatcher(platform: str):
    mod = PLATFORM_MODULES.get(platform)
    if not mod:
        raise ValueError(f"unknown platform: {platform}")
    return mod


def post(platform: str, account_id: UUID | str, content: str, media: list[str], *, gig_id=None, dry_run: bool = False):
    if dry_run:
        return {"attempted_clients": ["primary", "secondary", "tertiary"], "dry_run": True}
    return get_dispatcher(platform).post(account_id, content, media, gig_id=gig_id)


def broadcast(gig_id: UUID | str, per_platform: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """`per_platform` maps "linkedin"->{content, media}. Uses each platform's
    current primary account; skips platforms where no primary is live."""
    primaries = fetch_all(
        "SELECT platform, id FROM bot11_accounts WHERE role='primary' AND banned_at IS NULL"
    )
    results: dict[str, Any] = {}
    for row in primaries:
        plat = row["platform"]
        spec = per_platform.get(plat)
        if not spec:
            continue
        r = post(plat, row["id"], spec["content"], spec.get("media", []), gig_id=gig_id)
        results[plat] = r
    log.info("broadcast.done gig=%s platforms=%s", gig_id, list(results.keys()))
    return results
