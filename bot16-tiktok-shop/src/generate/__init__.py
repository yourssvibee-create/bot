"""Generate phase — angle scripter + render pipeline (reuses Bot 5)."""
from __future__ import annotations

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg
from src import notify as _notify

log = get_logger("bot16.generate")


def run() -> dict[str, int]:
    from .angle_scripter import three_angles
    from .pipeline import render_video

    queued = fetch_all(
        """
        SELECT * FROM bot16_products
        WHERE status = 'queued'
        ORDER BY score DESC NULLS LAST
        LIMIT %s
        """,
        (_cfg.daily_product_limit(),),
    )
    generated = 0
    for product in queued:
        try:
            angles = three_angles(dict(product))
        except Exception as e:  # noqa: BLE001
            log.exception("scripter failed for %s: %s", product["id"], e)
            continue
        videos: list[dict] = []
        for angle_name, script in angles.items():
            try:
                out = render_video(product=dict(product), angle=angle_name, script=script)
            except Exception as e:  # noqa: BLE001
                log.exception("render failed for %s/%s: %s", product["id"], angle_name, e)
                continue
            vid = _insert_video(
                product_id=product["id"],
                angle=angle_name,
                script=script,
                voice_path=out.get("voice_path"),
                video_path=out.get("video_path"),
                thumbnails=out.get("thumbnails") or [],
            )
            if vid:
                videos.append({
                    "id": vid,
                    "angle": angle_name,
                    "hook": script.splitlines()[0] if script else "",
                })
        if videos:
            execute("UPDATE bot16_products SET status = 'generating' WHERE id = %s", (product["id"],))
            try:
                _notify.send_product_batch_card(
                    str(product["id"]),
                    title=product.get("title") or "",
                    commission_pct=float(product.get("commission_pct") or 0),
                    price=float(product.get("price") or 0),
                    orders_7d=int(product.get("orders_7d") or 0),
                    cover_url=product.get("cover_image_url") or "",
                    videos=videos,
                )
            except Exception as e:  # noqa: BLE001
                log.warning("tg card failed for %s: %s", product["id"], e)
            generated += len(videos)
    log.info("generate complete: videos=%d", generated)
    return {"videos": generated}


def _insert_video(*, product_id, angle, script, voice_path, video_path, thumbnails) -> str | None:
    import json as _json
    row = fetch_one(
        """
        INSERT INTO bot16_videos
          (product_id, angle, script, voice_path, video_path, thumbnails_jsonb, rendered_at, status)
        VALUES (%s, %s, %s, %s, %s, %s, NOW(), 'pending')
        RETURNING id
        """,
        (product_id, angle, script, voice_path, video_path, _json.dumps(thumbnails)),
    )
    return str(row["id"]) if row else None
