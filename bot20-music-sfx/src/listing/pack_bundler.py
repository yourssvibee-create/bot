"""Bundle 10 same-mood tracks into a Gumroad pack with Flux-generated cover."""
from __future__ import annotations

import json
from pathlib import Path

from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src.cost import budget_enforcer

log = get_logger("bot20.listing.pack_bundler")

PACK_SIZE = 10
PACK_PRICE_CENTS = 1900  # $19


def _candidate_tracks(mood: str, use_case: str) -> list[dict]:
    return fetch_all(
        """
        SELECT t.id, t.title, t.mood, t.use_case
        FROM bot20_tracks t
        WHERE t.mood = %s AND t.use_case = %s
          AND NOT EXISTS (
            SELECT 1 FROM bot20_packs p
            WHERE p.track_ids_jsonb @> to_jsonb(ARRAY[t.id::text])
          )
        ORDER BY t.created_at DESC LIMIT 20
        """,
        (mood, use_case),
    )


def _flux_cover(mood: str, use_case: str) -> Path | None:
    if _cfg.dry_run():
        return None
    try:
        from shared.research import flux_generate  # type: ignore
    except Exception:
        log.warning("no_flux_helper")
        return None
    out = Path("data/bot20/covers") / f"{use_case}_{mood}.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        flux_generate(
            prompt=f"minimalist album cover, {mood} {use_case} music, abstract waveform",
            out_path=out,
        )
        return out
    except Exception as e:  # noqa: BLE001
        log.warning("flux_fail", extra={"err": str(e)[:200]})
        return None


def build_pack(*, mood: str, use_case: str) -> str | None:
    if not budget_enforcer.can_spend_pack():
        log.info("budget_hit_pack")
        return None
    tracks = _candidate_tracks(mood, use_case)
    if len(tracks) < PACK_SIZE:
        return None
    chosen = tracks[:PACK_SIZE]
    title = f"{use_case.title()} {mood.title()} Pack (10 tracks)"
    cover = _flux_cover(mood, use_case)
    rows = fetch_all(
        """
        INSERT INTO bot20_packs (title, mood, use_case, track_ids_jsonb,
                                 cover_path, price_cents, status)
        VALUES (%s, %s, %s, %s::jsonb, %s, %s, 'draft')
        RETURNING id
        """,
        (title, mood, use_case,
         json.dumps([str(t["id"]) for t in chosen]),
         str(cover) if cover else None, PACK_PRICE_CENTS),
    )
    pack_id = rows[0]["id"] if rows else None
    if pack_id:
        budget_enforcer.record_pack(pack_id)
        log.info("built_pack", extra={"pack_id": str(pack_id), "tracks": len(chosen)})
    return pack_id


def on_sale(pack_id: str) -> None:
    execute(
        "UPDATE bot20_packs SET sales_count = sales_count + 1 WHERE id = %s",
        (pack_id,),
    )


__all__ = ["PACK_SIZE", "PACK_PRICE_CENTS", "build_pack", "on_sale"]
