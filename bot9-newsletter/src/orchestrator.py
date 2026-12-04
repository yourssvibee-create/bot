"""Bot 9 — 9-step pipeline orchestrator.

CLI entry points (invoked from GHA):

  python -m src.orchestrator research     # Step 1: enqueue topic candidates + push to Telegram
  python -m src.orchestrator draft        # Step 2–5: pop approved topic, write, send approval card
  python -m src.orchestrator dispatch     # Step 6–8: push approved edition through Beehiiv + blog + 9 republish
  python -m src.orchestrator repurpose    # Step 9: hand off to Bot 2 + Bot 5 queues
  python -m src.orchestrator backlinks    # 24h-later: poll backlink live status
  python -m src.orchestrator smoke        # 10 non-destructive health checks

Never publishes externally unless BOT9_PUBLISH_LIVE=true AND the edition has
an `approved_at` timestamp.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path
from typing import Iterable

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from shared.db import execute, fetch_one, fetch_all
from shared.logging import get_logger

from src import config as _cfg  # noqa: F401  (fires require_bot_id)
from src import notify
from src import publishers as _pubs
from src.enforce.canonical import canonical_for_slug
from src.publishers import PRIMARY, REPUBLISH, REPUBLISH_PLATFORMS
from src.repurpose import dispatcher as _dispatch
from src.topics import queue as _topics
from src.backlinks import poller as _backlinks

log = get_logger("bot9.orchestrator")


# ─── Step 1 — Research ───────────────────────────────────────────────────
def research() -> int:
    """Enqueue 5 fresh topic candidates per run (manual seeds for now; a
    Trends/Firecrawl pass is wired in step 4 of the shared research module).
    Each new topic pushes a Telegram approval card.
    """
    seeds = _seed_candidates()
    added = 0
    for c in seeds:
        tid = _topics.enqueue(c)
        if tid is None:
            continue
        added += 1
        try:
            notify.topic_candidate(tid, c.title, c.angle, c.seo_keyword, c.trend_score)
        except Exception as e:
            log.warning("bot9.research.telegram_fail", extra={"err": str(e)})
    log.info("bot9.research.done", extra={"added": added})
    return added


def _seed_candidates() -> list["_topics.TopicCandidate"]:
    """Starter topic seeds. Real research pass will replace these from
    Google Trends + Firecrawl reddit scrape.
    """
    base = [
        ("How SMBs should respond to 1-star Google reviews (10-shop playbook)",
         "review-strategy", "respond to google reviews"),
        ("Birdeye vs Ominvo: a plain comparison for SMB owners",
         "birdeye-alt",     "birdeye alternative"),
        ("Local SEO in 2027: the 4 ranking factors Google won't talk about",
         "local-seo",       "local seo 2027"),
        ("The review-response template that cut churn 22% at a 12-location med spa",
         "case-study",      "review response template"),
        ("Why ignoring Google Business Profile Q&A is costing SMBs 8% of leads",
         "smb-seo",         "google business profile q&a"),
    ]
    out = []
    for title, angle, kw in base:
        out.append(_topics.TopicCandidate(
            slug=_topics._slugify(title),
            title=title,
            angle=angle,
            seo_keyword=kw,
            source="seed",
            trend_score=None,
        ))
    return out


# ─── Step 2–5 — Draft ────────────────────────────────────────────────────
def draft() -> dict | None:
    """Pop next approved topic → write → create bot9_editions row →
    Telegram approval card. Does NOT publish.
    """
    topic = _topics.next_approved()
    if not topic:
        log.info("bot9.draft.no_approved_topic")
        return None

    from src.writer.newsletter import write
    try:
        draft = write(topic)
    except Exception as e:
        log.exception("bot9.draft.write_failed")
        execute(
            "INSERT INTO bot9_rejected (ref_kind, ref_id, reason, payload) VALUES ('topic', %s, 'write_failed', %s)",
            (topic["id"], {"err": str(e)}),
        )
        return None

    row = fetch_one(
        """
        INSERT INTO bot9_editions (topic_id, slug, title, body_md, status)
        VALUES (%s, %s, %s, %s, 'awaiting_tap')
        ON CONFLICT (slug) DO UPDATE SET
            body_md = EXCLUDED.body_md,
            status  = 'awaiting_tap',
            updated_at = now()
        RETURNING id
        """,
        (topic["id"], draft.slug, draft.title, draft.body_md),
    )
    eid = int(row["id"])
    _topics.mark_used(topic["id"])

    lead = draft.body_md.lstrip("# ").strip()[:300]
    targets = ("beehiiv", "blog") + REPUBLISH_PLATFORMS
    try:
        msg_id = notify.newsletter_draft(eid, draft.title, lead, targets)
        if msg_id:
            execute(
                "UPDATE bot9_editions SET approval_msg_id=%s WHERE id=%s",
                (msg_id, eid),
            )
    except Exception as e:
        log.warning("bot9.draft.telegram_fail", extra={"err": str(e)})

    return {"edition_id": eid, "slug": draft.slug, "title": draft.title}


# ─── Step 6–8 — Dispatch ─────────────────────────────────────────────────
def dispatch(edition_id: int | None = None) -> dict:
    """Push the approved edition through: Beehiiv → blog → 10 republish
    platforms (staggered). Enforcement (canonical + bio + inline links) runs
    inside every publisher's `publish()`.
    """
    if edition_id is None:
        row = fetch_one(
            "SELECT * FROM bot9_editions WHERE status='approved' ORDER BY approved_at ASC LIMIT 1"
        )
    else:
        row = fetch_one("SELECT * FROM bot9_editions WHERE id=%s", (edition_id,))

    if not row:
        return {"ok": False, "error": "no_approved_edition"}

    eid = int(row["id"])
    results: dict[str, dict] = {}

    # Primary first — blog, then Beehiiv.
    # Voice pack v2: blog.ominvo.com is the canonical master, so it must
    # publish before Beehiiv so the canonical URL exists before any republish.
    for name in ("blog", "beehiiv"):
        pub = PRIMARY[name]
        res = pub.publish(edition=row, body_md=row["body_md"])
        results[name] = _record_republish(eid, name, res)

    # Rewrite + republish, staggered.
    stagger = _cfg.get_int("BOT9_PLATFORM_STAGGER_MIN", 12) * 60
    first = True
    from src.writer.platform_rewriter import rewrite
    for name in REPUBLISH_PLATFORMS:
        if not first:
            time.sleep(stagger)
        first = False
        try:
            variant = rewrite(row["body_md"], platform=name)  # type: ignore[arg-type]
            res = REPUBLISH[name].publish(edition=row, body_md=variant.body_md)
        except Exception as e:
            log.exception("bot9.dispatch.platform_failed", extra={"platform": name})
            res = _pubs.PublishResult(platform=name, ok=False, error=str(e))
        results[name] = _record_republish(eid, name, res)

    any_ok = any(r.get("ok") for r in results.values())
    execute(
        "UPDATE bot9_editions SET status=%s, updated_at=now() WHERE id=%s",
        ("published" if any_ok else "failed", eid),
    )

    try:
        notify.publish_report(eid, row["title"], results)
    except Exception:
        log.warning("bot9.dispatch.telegram_fail")

    return {"ok": any_ok, "edition_id": eid, "results": results}


def _record_republish(eid: int, platform: str, res) -> dict:
    execute(
        """
        INSERT INTO bot9_republishes
            (edition_id, platform, platform_url, platform_post_id,
             canonical_set, bio_included, inline_link_count,
             status, error, dispatched_at, published_at)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, now(), %s)
        ON CONFLICT (edition_id, platform) DO UPDATE SET
            platform_url      = EXCLUDED.platform_url,
            platform_post_id  = EXCLUDED.platform_post_id,
            canonical_set     = EXCLUDED.canonical_set,
            bio_included      = EXCLUDED.bio_included,
            inline_link_count = EXCLUDED.inline_link_count,
            status            = EXCLUDED.status,
            error             = EXCLUDED.error,
            published_at      = EXCLUDED.published_at
        """,
        (
            eid, platform, res.platform_url, res.platform_post_id,
            res.canonical_set, res.bio_included, res.inline_link_count,
            "published" if res.ok and not res.dry_run else ("skipped" if res.dry_run else "failed"),
            res.error,
            None if (not res.ok or res.dry_run) else _now_iso(),
        ),
    )
    return {
        "ok": res.ok, "dry_run": res.dry_run,
        "platform_url": res.platform_url, "error": res.error,
    }


def _now_iso() -> str:
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).isoformat()


# ─── Step 9 — Social repurpose ───────────────────────────────────────────
def repurpose(edition_id: int | None = None) -> dict:
    if edition_id is None:
        row = fetch_one(
            "SELECT id FROM bot9_editions WHERE status='published' "
            "ORDER BY updated_at DESC LIMIT 1"
        )
        if not row:
            return {"ok": False, "error": "no_published_edition"}
        edition_id = int(row["id"])
    return _dispatch.dispatch(edition_id)


# ─── 24h-later — Backlinks ───────────────────────────────────────────────
def backlinks() -> dict:
    n = _backlinks.run()
    return {"ok": True, "checked": n}


# ─── Smoke tests ─────────────────────────────────────────────────────────
def smoke() -> int:
    """10 non-destructive checks. Returns 0 on all-pass, >0 on any fail."""
    from src.enforce import apply as _apply
    from src.enforce.canonical import canonical_for_slug, enforce_canonical
    from src.enforce.inline_links import ensure_inline_links

    fails = 0
    def _check(name, cond):
        nonlocal fails
        status = "PASS" if cond else "FAIL"
        print(f"  [{status}] {name}")
        if not cond:
            fails += 1

    # 1. require_bot_id enforced (import-time already succeeded).
    _check("bot_id guard", True)

    # 2. canonical_for_slug rejects bad slugs
    try:
        canonical_for_slug("Bad Slug!")
        _check("canonical rejects bad slug", False)
    except ValueError:
        _check("canonical rejects bad slug", True)

    # 3. canonical_for_slug happy path
    _check(
        "canonical builds url",
        canonical_for_slug("local-seo-2027").endswith("/local-seo-2027"),
    )

    # 4. enforce_canonical inserts a tag when none present
    res = enforce_canonical("<html><head></head><body>hi</body></html>", slug="local-seo-2027")
    _check("enforce_canonical inserts tag", res.was_corrected and 'rel="canonical"' in res.html)

    # 5. inline-link floor injects when below MIN
    body = "# Topic\n\nOnly one link: [Ominvo](https://ominvo.com)\n"
    new_body, lc = ensure_inline_links(body, seed=1)
    _check("inline_links floor", lc.ok and lc.count >= 2)

    # 6. enforce.apply refuses empty body
    try:
        _apply("", slug="x", fmt="md")
        _check("enforce.apply refuses empty", False)
    except Exception:
        _check("enforce.apply refuses empty", True)

    # 7. enforce.apply happy path produces body + canonical URL
    body = "# X\n\n[Ominvo](https://ominvo.com) and [features](https://ominvo.com/features/dashboard).\n"
    payload = _apply(body, slug="smoke", fmt="md")
    _check("enforce.apply returns canonical", payload.canonical_url.endswith("/smoke"))
    _check("enforce.apply appends bio",       payload.bio_included)

    # 8. publishers registry covers all 10 republish platforms
    _check("10 republish platforms", len(REPUBLISH_PLATFORMS) == 10)

    # 9. publish_live defaults false
    _check("publish_live default off", _cfg.publish_live() is False)

    # 10. dry-run dispatch produces PublishResult(ok=True, dry_run=True)
    dummy_edition = {"id": 0, "slug": "smoke", "title": "Smoke"}
    r = PRIMARY["beehiiv"].publish(edition=dummy_edition, body_md=body)
    _check("dry-run beehiiv ok", r.ok and r.dry_run and r.canonical_set)

    print(f"\n{'ALL PASS' if fails == 0 else f'{fails} FAIL'}")
    return fails


# ─── CLI ─────────────────────────────────────────────────────────────────
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser("bot9.orchestrator")
    ap.add_argument("cmd", choices=["research", "draft", "dispatch", "repurpose", "backlinks", "smoke"])
    ap.add_argument("--edition-id", type=int, default=None)
    args = ap.parse_args(argv)

    if args.cmd == "research":
        n = research()
        print(f"enqueued={n}")
        return 0
    if args.cmd == "draft":
        r = draft()
        print(r)
        return 0
    if args.cmd == "dispatch":
        r = dispatch(args.edition_id)
        print(r)
        return 0 if r.get("ok") else 1
    if args.cmd == "repurpose":
        r = repurpose(args.edition_id)
        print(r)
        return 0 if r.get("ok") else 1
    if args.cmd == "backlinks":
        r = backlinks()
        print(r)
        return 0
    if args.cmd == "smoke":
        return smoke()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
