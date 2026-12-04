"""Bot 4 content → bot4_content_queue → Bot 2 dispatch (@shopominvo accounts).

Bot 2 owns the browser sessions + API adapters. Bot 4 doesn't duplicate
any of that — it just enqueues items into `bot4_content_queue` with the
account-handle hint set to the @shopominvo family. A follow-up consumer on
Bot 2 reads this queue and dispatches via its existing adapters, scoped to
the shop accounts.

Platforms routed here (brief — LinkedIn deliberately skipped):
  tiktok · instagram (reels) · youtube_shorts · pinterest · reddit
  facebook_marketplace · x · threads

This router does NOT call Bot 2's adapters directly. It writes rows. The
`BOT4_CONTENT_LIVE` kill-switch gates the write — when off, the router
logs the intended enqueue and returns DRY.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from shared.db import fetch_one
from shared.logging import get_logger

from src import config as _cfg
from src.content.caption_generator import Caption

log = get_logger("bot4.dispatch.router")


# Handle family used by Bot 2 when it reads bot4_content_queue — tells the
# session pool which login to pick. Account sessions get captured by the
# user; this router only names the family.
_HANDLE_FAMILY = "shopominvo"


@dataclass(frozen=True)
class EnqueueResult:
    platform: str
    status: str                     # "queued" | "flagged" | "dry" | "blocked" | "fail"
    detail: str = ""
    row_id: str | None = None


def _status_for(caption: Caption) -> str:
    return "flagged" if caption.anti_pillar_findings else "queued"


def enqueue_captions(
    product_id: str,
    captions: Iterable[Caption],
    *,
    hook_family: str,
    launch_day: int = 1,
) -> list[EnqueueResult]:
    """Write each caption to `bot4_content_queue`.

    - When `BOT4_CONTENT_LIVE` is off: no DB write; returns DRY per caption.
    - When a caption is flagged by shop-mode anti_pillar: row still writes,
      with status='flagged' — approval card picks it up for human review,
      and Bot 2's consumer skips flagged rows until they're cleared.
    """
    results: list[EnqueueResult] = []
    live = _cfg.content_live()
    for cap in captions:
        if not live:
            log.info("enqueue_dry platform=%s product=%s findings=%s",
                     cap.platform, product_id, cap.anti_pillar_findings)
            results.append(EnqueueResult(cap.platform, "dry",
                                         "BOT4_CONTENT_LIVE=false"))
            continue
        try:
            row = fetch_one(
                """
                INSERT INTO bot4_content_queue
                    (product_id, platform, handle_family, hook_family,
                     body, status, findings_jsonb, launch_day)
                VALUES (%s::uuid, %s, %s, %s, %s, %s, %s::jsonb, %s)
                RETURNING id
                """,
                (
                    product_id, cap.platform, _HANDLE_FAMILY, hook_family,
                    cap.body, _status_for(cap),
                    _json(list(cap.anti_pillar_findings)),
                    launch_day,
                ),
            )
            row_id = str(row["id"]) if row else None
            results.append(EnqueueResult(cap.platform, _status_for(cap),
                                         "", row_id))
        except Exception as e:  # noqa: BLE001
            log.warning("enqueue_fail platform=%s product=%s err=%s",
                        cap.platform, product_id, e)
            results.append(EnqueueResult(cap.platform, "fail", str(e)))
    return results


def _json(obj) -> str:
    import json
    return json.dumps(obj)


__all__ = ["EnqueueResult", "enqueue_captions"]
