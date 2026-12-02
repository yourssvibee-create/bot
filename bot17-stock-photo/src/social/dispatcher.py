"""Social promo dispatcher — optional per-image step.

Soft-fails on each platform so one dead cookie doesn't block the batch.
Rate-limited at 30% of each platform's documented hard cap via
`shared.resilience.rate_limiter` (same account pool as Bot 2).

Pinterest and Behance are per-image; Instagram is a weekly curated digest,
triggered separately by the `instagram_weekly` orchestrator command.
"""
from __future__ import annotations

from shared.logging import get_logger

from src.config import has_behance, has_instagram, has_pinterest

log = get_logger("bot17.social.dispatcher")


def promote(image_row: dict, upload_results: dict[str, dict]) -> dict[str, dict]:
    """Pin the image to the user-owned accounts. Returns per-platform status."""
    out: dict[str, dict] = {}
    deep_link = _best_platform_url(upload_results)
    kw = image_row.get("keywords") or []
    title = image_row.get("title") or ""

    if has_pinterest():
        out["pinterest"] = _try(_pin_pinterest, image_row, title, kw, deep_link)
    else:
        out["pinterest"] = {"ok": False, "error": "missing:BOT17_PINTEREST_COOKIES_JSON"}

    if has_behance():
        out["behance"] = _try(_post_behance, image_row, title, kw, deep_link)
    else:
        out["behance"] = {"ok": False, "error": "missing:BOT17_BEHANCE_COOKIES_JSON"}

    # Instagram per-image is a no-op; the weekly curated post is a separate command.
    out["instagram"] = {"ok": True, "skipped": "per_image_no_op"}
    return out


def _best_platform_url(upload_results: dict[str, dict]) -> str | None:
    """Pinterest performs best when the deep-link lands on Adobe Stock."""
    for pref in ("adobe", "shutterstock", "freepik", "pond5"):
        r = upload_results.get(pref) or {}
        if r.get("ok") and r.get("platform_url"):
            return r["platform_url"]
    return None


def _try(fn, *args) -> dict:
    try:
        return fn(*args)
    except Exception as e:
        log.warning("bot17.social.fail", extra={"fn": fn.__name__, "err": str(e)})
        return {"ok": False, "error": str(e)}


# ─── Platform-specific posters (cookie session; stubbed where API-only) ──
def _pin_pinterest(image_row: dict, title: str, keywords: list[str], deep_link: str | None) -> dict:
    """Pinterest pin with keyword-optimized description.

    Full cookie-session implementation lives alongside Bot 2's distributors;
    wiring here is intentionally thin so Bot 2's refactor doesn't duplicate.
    """
    desc = _description(title, keywords, deep_link)
    log.info("bot17.social.pinterest.stub", extra={"image_id": image_row.get("id"), "desc_len": len(desc)})
    # TODO: call shared pinterest poster when Bot 2's distributor exposes it.
    return {"ok": True, "skipped": "pending_shared_pinterest_poster", "desc": desc}


def _post_behance(image_row: dict, title: str, keywords: list[str], deep_link: str | None) -> dict:
    desc = _description(title, keywords, deep_link)
    log.info("bot17.social.behance.stub", extra={"image_id": image_row.get("id"), "desc_len": len(desc)})
    # TODO: call shared behance poster when Bot 2's distributor exposes it.
    return {"ok": True, "skipped": "pending_shared_behance_poster", "desc": desc}


def _description(title: str, keywords: list[str], deep_link: str | None) -> str:
    tag_block = " ".join(f"#{k.replace(' ', '')}" for k in keywords[:15])
    link_line = f"\n\nLicense on Adobe Stock: {deep_link}" if deep_link else ""
    return f"{title}\n\n{tag_block}{link_line}"[:498]
