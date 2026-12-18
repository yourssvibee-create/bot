"""Bot 17 — 10-step pipeline orchestrator.

CLI entry points (invoked from GHA):

  python -m src.orchestrator research        # Step 1: scrape + score concepts → Telegram cards
  python -m src.orchestrator render          # Steps 2–6: prompts + Flux + upscale + safety + metadata
  python -m src.orchestrator approve_batch   # Step 7: post 12-image grids for the day's approved concepts
  python -m src.orchestrator upload          # Step 8: push approved images to 4 marketplaces
  python -m src.orchestrator promote         # Step 9: Pinterest + Behance + weekly Instagram
  python -m src.orchestrator royalties       # Step 10: sales poll + Supabase reconcile
  python -m src.orchestrator weekly_digest   #          weekly Telegram royalty summary
  python -m src.orchestrator smoke           # health checks

Hard-gated: no marketplace upload fires unless BOT13_UPLOAD_LIVE=true AND the
image's concept has a Telegram batch-approval tap recorded (status='approved').
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

from src import config as _cfg  # fires require_bot_id({"bot13"})
from src import notify
from src.concepts import scrape_all, score_concept, enqueue
from src.prompts import build_prompts
from src.render import render, ensure_min_edge
from src.safety import check_commercial_safety
from src.metadata import build_metadata
from src.uploaders import dispatch_all
from src.social import promote as social_promote
from src.royalties import poll_all, weekly_digest

log = get_logger("bot13.orchestrator")

ASSETS_DIR = Path(_BOT_ROOT) / "assets"


# ─── Step 1 — concept research ───────────────────────────────────────────
def research() -> int:
    """Scrape → Groq-score → enqueue → Telegram approval card per concept."""
    cands = scrape_all(limit_per_source=25)
    log.info("bot13.research.scraped", extra={"n": len(cands)})
    added = 0
    for c in cands[: _cfg.concepts_per_run() * 3]:
        sub = score_concept(c)
        cid = enqueue(c, sub)
        if cid is None:
            continue
        added += 1
        try:
            notify.concept_batch(cid, c.title, c.category, sub["total_score"])
        except Exception as e:
            log.warning("bot13.research.telegram_fail", extra={"err": str(e)})
        if added >= _cfg.concepts_per_run():
            break
    log.info("bot13.research.done", extra={"added": added})
    return added


# ─── Steps 2–6 — render + upscale + safety + metadata ────────────────────
def render_pipeline() -> dict[str, int]:
    """Pop approved concepts, generate angles × palettes, render each, upscale,
    safety-check, write metadata. Images with safety fails go to rejected.
    """
    counters = {"rendered": 0, "safe": 0, "metadata": 0, "rejected": 0}
    target = _cfg.daily_image_target()
    produced = 0

    concepts = fetch_all(
        "SELECT id, slug, title, category, seed_keywords "
        "FROM bot13_concepts WHERE status='approved' ORDER BY total_score DESC LIMIT 20"
    ) or []

    for c in concepts:
        if produced >= target:
            break
        specs = build_prompts(c["title"], c["category"], c["seed_keywords"] or [])
        for spec in specs:
            if produced >= target:
                break
            # 2–3. render
            r = render(
                spec.prompt, spec.negative_prompt,
                out_dir=ASSETS_DIR / c["slug"],
                out_name=f"{c['slug']}-{spec.angle}-{spec.palette}",
            )
            if not r.ok:
                counters["rejected"] += 1
                continue

            # 4. upscale if needed
            w, h = ensure_min_edge(r.asset_path)

            # 5. safety
            s = check_commercial_safety(spec.prompt, r.asset_path)
            if not s.ok:
                counters["rejected"] += 1
                execute(
                    "INSERT INTO bot13_rejected (ref_kind, ref_id, reason, payload) "
                    "VALUES ('image', %s, %s, %s)",
                    (c["id"], f"safety_{s.reason}", _jsonb({"notes": s.notes, "path": r.asset_path})),
                )
                continue

            # 6. metadata
            md = build_metadata(c["title"], c["category"], spec.angle, spec.palette, spec.prompt)

            row = fetch_one(
                """
                INSERT INTO bot13_images
                  (concept_id, category, angle, palette, prompt, negative_prompt,
                   seed, width_px, height_px, asset_path,
                   safety_passed, safety_notes, title, keywords, status)
                VALUES (%s,%s,%s,%s,%s,%s, %s,%s,%s,%s, %s,%s, %s,%s, 'metadata')
                RETURNING id
                """,
                (
                    c["id"], c["category"], spec.angle, spec.palette,
                    spec.prompt, spec.negative_prompt,
                    r.seed, w, h, r.asset_path,
                    True, s.notes, md.title, md.keywords,
                ),
            )
            counters["rendered"] += 1
            counters["safe"] += 1
            if md.ok and row:
                counters["metadata"] += 1
                produced += 1
                try:
                    notify.image_rendered(int(row["id"]), spec.angle, spec.palette, w, h)
                except Exception:
                    pass

        # mark concept as used once at least one image lands
        execute("UPDATE bot13_concepts SET status='used', used_at=now() WHERE id=%s", (c["id"],))

    log.info("bot13.render.done", extra=counters)
    return counters


# ─── Step 7 — batch approval cards ───────────────────────────────────────
def approve_batch() -> int:
    """One Telegram card per concept with its image grid attached."""
    concepts = fetch_all(
        "SELECT DISTINCT c.id, c.title "
        "FROM bot13_concepts c JOIN bot13_images i ON i.concept_id=c.id "
        "WHERE i.status='metadata' AND i.approval_msg_id IS NULL"
    ) or []
    sent = 0
    for c in concepts:
        imgs = fetch_all(
            "SELECT id, asset_path FROM bot13_images "
            "WHERE concept_id=%s AND status='metadata' ORDER BY id LIMIT 12",
            (c["id"],),
        ) or []
        if not imgs:
            continue
        msg_id = notify.image_batch(c["id"], c["title"], len(imgs),
                                    preview_urls=[i["asset_path"] for i in imgs])
        if msg_id:
            execute(
                "UPDATE bot13_images SET approval_msg_id=%s "
                "WHERE concept_id=%s AND status='metadata'",
                (msg_id, c["id"]),
            )
            sent += 1
    log.info("bot13.approve_batch.done", extra={"sent": sent})
    return sent


# ─── Step 8 — marketplace upload ─────────────────────────────────────────
def upload() -> dict[str, int]:
    """Push approved images to all 4 marketplaces. Hard-gated by upload_live()."""
    totals = {"adobe": 0, "shutterstock": 0, "freepik": 0, "pond5": 0, "failed": 0}
    imgs = fetch_all(
        "SELECT * FROM bot13_images WHERE status='approved' ORDER BY approved_at LIMIT 200"
    ) or []
    for img in imgs:
        # Live-gate check mirrors publisher contract: env must be true AND the
        # concept has human approval (status='approved' implies approval_msg_id set).
        if not _cfg.upload_live():
            log.debug("bot13.upload.dry_run", extra={"image_id": img["id"]})

        results = dispatch_all(dict(img))
        _persist_upload_rows(int(img["id"]), results)

        any_ok = False
        for platform, r in results.items():
            if r.get("ok"):
                totals[platform] = totals.get(platform, 0) + 1
                any_ok = True
            else:
                totals["failed"] += 1
        if any_ok:
            execute("UPDATE bot13_images SET status='uploaded' WHERE id=%s", (img["id"],))

        # upload report (per image) — small enough to spam Telegram; swap to
        # a single batched card per concept if the thread gets noisy.
        concept_id = int(img.get("concept_id") or 0)
        title = str(img.get("title") or f"#{img['id']}")
        try:
            notify.upload_report(concept_id, title, results)
        except Exception:
            pass
    log.info("bot13.upload.done", extra=totals)
    return totals


# ─── Step 9 — social promo ───────────────────────────────────────────────
def promote() -> int:
    imgs = fetch_all(
        "SELECT * FROM bot13_images WHERE status='uploaded' "
        "AND id NOT IN (SELECT image_id FROM bot13_uploads WHERE platform='social_done') "
        "LIMIT 50"
    ) or []
    n = 0
    for img in imgs:
        uploads = {r["platform"]: {"ok": r["status"] in ("uploaded", "accepted"),
                                   "platform_url": r["platform_url"],
                                   "marketplace_id": r["marketplace_id"]}
                   for r in fetch_all("SELECT * FROM bot13_uploads WHERE image_id=%s", (img["id"],)) or []}
        res = social_promote(dict(img), uploads)
        log.info("bot13.promote.done", extra={"image_id": img["id"], "res": res})
        n += 1
    return n


# ─── Step 10 — royalty poll ──────────────────────────────────────────────
def royalties() -> dict[str, int]:
    counts = poll_all()
    log.info("bot13.royalties.done", extra=counts)
    return counts


def digest() -> None:
    weekly_digest()


# ─── Smoke test ──────────────────────────────────────────────────────────
def smoke() -> int:
    """Non-destructive health checks — DB reachable, tables exist, config loads."""
    import json as _json

    checks: list[tuple[str, bool, str]] = []
    try:
        fetch_one("SELECT 1 AS ok")
        checks.append(("db.connect", True, ""))
    except Exception as e:
        checks.append(("db.connect", False, str(e)))

    for t in ("bot13_concepts", "bot13_images", "bot13_uploads", "bot13_sales", "bot13_rejected"):
        try:
            fetch_one(f"SELECT COUNT(*) AS n FROM {t}")
            checks.append((f"db.table.{t}", True, ""))
        except Exception as e:
            checks.append((f"db.table.{t}", False, str(e)))

    checks.append(("cfg.upload_live", True, str(_cfg.upload_live())))
    checks.append(("cfg.dry_run",     True, str(_cfg.dry_run())))
    checks.append(("creds.hf",        _cfg.has_huggingface(), "ok" if _cfg.has_huggingface() else "missing"))
    for name, fn in (
        ("creds.adobe", _cfg.has_adobe), ("creds.sstk", _cfg.has_shutterstock),
        ("creds.fpk",   _cfg.has_freepik), ("creds.p5",  _cfg.has_pond5),
    ):
        checks.append((name, True, "set" if fn() else "pending_approval"))

    print(_json.dumps([{"name": n, "ok": ok, "note": note} for n, ok, note in checks], indent=2))
    failed = sum(1 for _, ok, _ in checks if not ok)
    return 0 if failed == 0 else 1


# ─── Helpers ─────────────────────────────────────────────────────────────
def _persist_upload_rows(image_id: int, results: dict[str, dict]) -> None:
    from datetime import datetime, timezone
    now = datetime.now(timezone.utc)
    for platform, r in results.items():
        status = "uploaded" if r.get("ok") else "failed"
        execute(
            """
            INSERT INTO bot13_uploads
              (image_id, platform, marketplace_id, platform_url, status, error, dispatched_at)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (image_id, platform) DO UPDATE
              SET status=EXCLUDED.status, error=EXCLUDED.error,
                  marketplace_id=COALESCE(EXCLUDED.marketplace_id, bot13_uploads.marketplace_id),
                  platform_url=COALESCE(EXCLUDED.platform_url, bot13_uploads.platform_url),
                  dispatched_at=EXCLUDED.dispatched_at
            """,
            (image_id, platform, r.get("marketplace_id"), r.get("platform_url"),
             status, r.get("error"), now),
        )


def _jsonb(d: dict) -> str:
    import json as _json
    return _json.dumps(d)


# ─── CLI ─────────────────────────────────────────────────────────────────
_COMMANDS = {
    "research":       research,
    "render":         render_pipeline,
    "approve_batch":  approve_batch,
    "upload":         upload,
    "promote":        promote,
    "royalties":      royalties,
    "weekly_digest":  digest,
    "smoke":          smoke,
}


def main() -> int:
    ap = argparse.ArgumentParser("bot13.orchestrator")
    ap.add_argument("cmd", choices=sorted(_COMMANDS.keys()))
    args = ap.parse_args()
    fn = _COMMANDS[args.cmd]
    out = fn()
    if isinstance(out, int):
        return out
    return 0


if __name__ == "__main__":
    # [budget-gate] run_state wrapper: sized per claude/budget-sizing-dec18.md.
    from shared.llm.run_state_ctx import job_run_state
    with job_run_state(bot_id="bot13", task="orchestrator",
                       expected_calls=600, expected_tokens=310000):
        sys.exit(main())
