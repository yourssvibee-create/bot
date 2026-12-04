"""Reddit discovery layer for Bot 18.

Rules:
  * 1 self-post per subreddit per 7 days (strict).
  * Preview card is required (text-only posts get auto-filtered on these subs).
  * Social Club link goes in the FIRST comment, not the post body.
  * Account health ≥ 90d age and ≥ 500 karma (checked by shared helper).
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from shared.caps import SHARED_PLATFORMS  # noqa: F401 — intent: route through shared caps too
from shared.db import execute, fetch_all
from shared.logging import get_logger

from src import config as _cfg
from src.validators import anti_pillar_check
from src.cost import budget_enforcer

log = get_logger("bot14.viral.subreddit")

_POST_COOLDOWN_DAYS = 7


def _allowed_subs() -> list[str]:
    rows = fetch_all("SELECT subreddit FROM bot14_subreddit_allowlist")
    return [r["subreddit"] for r in rows]


def _last_post(sub: str) -> datetime | None:
    rows = fetch_all(
        "SELECT MAX(posted_at) AS p FROM bot14_subreddit_posts WHERE subreddit = %s",
        (sub,),
    )
    return rows[0]["p"] if rows and rows[0]["p"] else None


def _title_for(map_row: dict, personality: str) -> str:
    return (
        f"{personality.replace('_',' ').title()} race in {map_row['region']} "
        f"— {map_row.get('vehicle_class','mixed')}, "
        f"{map_row.get('checkpoint_count') or '?'} checkpoints"
    )


def post_round(*, max_posts: int = 3) -> int:
    if not _cfg.pitch_live():
        return 0
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=_POST_COOLDOWN_DAYS)
    due_subs: list[str] = []
    for sub in _allowed_subs():
        last = _last_post(sub)
        if last is None or last < cutoff:
            due_subs.append(sub)
        if len(due_subs) >= max_posts:
            break

    if not due_subs:
        return 0

    maps = fetch_all(
        """
        SELECT m.id, m.title, m.rsc_url, m.race_type, m.region, m.vehicle_class,
               m.checkpoint_count, m.preview_path
        FROM bot14_maps m
        WHERE m.status = 'uploaded' AND m.preview_path IS NOT NULL
        ORDER BY m.uploaded_at DESC LIMIT 10
        """
    )
    if not maps:
        log.info("no_maps_with_preview")
        return 0

    posted = 0
    for sub, m in zip(due_subs, maps):
        title = _title_for(m, personality=m.get("race_type", "standard"))
        if not anti_pillar_check.reddit_post_ok(title, has_preview_card=True):
            continue
        if not budget_enforcer.can_spend_on_map(str(m["id"]), extra_cents=0):
            continue
        if _submit(sub, title, preview_path=m["preview_path"], rsc_url=m["rsc_url"]):
            execute(
                "INSERT INTO bot14_subreddit_posts (subreddit, map_id) VALUES (%s, %s)",
                (sub, m["id"]),
            )
            posted += 1
    return posted


def _submit(sub: str, title: str, *, preview_path: str, rsc_url: str) -> bool:
    if _cfg.dry_run():
        log.info("dry_run_reddit", extra={"sub": sub, "title": title})
        return True
    # Real submit path lives in shared.research or bot1 reddit adapter — stub:
    try:
        from shared.research import reddit_submit  # type: ignore
    except Exception:
        log.warning("no_reddit_adapter")
        return False
    try:
        post_url = reddit_submit(
            subreddit=sub, title=title, image_path=preview_path, first_comment=rsc_url
        )
        log.info("posted", extra={"sub": sub, "url": post_url})
        return True
    except Exception as e:  # noqa: BLE001
        log.warning("reddit_submit_fail", extra={"sub": sub, "err": str(e)[:200]})
        return False


__all__ = ["post_round"]
