"""Bot 5 main entry point.

Sub-commands:
  discover        — pull candidates per niche, rank, upsert into bot5_topics
  script          — pick top new topics, generate scripts, persist
  render          — synthesize TTS, slides, SRT, run ffmpeg, write bot5_renders
  gate            — evaluate pending renders against virality rules
  queue_upload    — for passed renders, create bot5_uploads rows, send approval cards
  bootstrap       — one-shot: insert 3 niche rows + generate reference voice samples
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # fires require_bot_id({"bot5"})
from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger
from shared.telegram import send_message

log = get_logger("bot5.orchestrator")


ASSETS_DIR = _BOT_ROOT / "assets"
OUTPUT_DIR = _BOT_ROOT / "output"


# ─── discover ───────────────────────────────────────────────────────────
def cmd_discover(niche_slug: str | None) -> int:
    from src.discovery import rank_and_persist

    rows = fetch_all(
        "SELECT id, slug FROM bot5_niches" + (" WHERE slug = %s" % "%s" if niche_slug else ""),
        (niche_slug,) if niche_slug else None,
    )
    if not rows:
        log.warning("no niches in bot5_niches; run `orchestrator.py bootstrap` first")
        return 1

    seeds_by_niche = _seed_config()
    total_new = 0
    for n in rows:
        cfg = seeds_by_niche.get(n["slug"], {})
        new = rank_and_persist(
            niche_id=str(n["id"]),
            seeds=cfg.get("seeds", [n["slug"]]),
            subreddits=cfg.get("subreddits", []),
            top_n=20,
        )
        total_new += new
        log.info("discover.%s new=%d", n["slug"], new)
    log.info("discover.summary niches=%d new_topics=%d", len(rows), total_new)
    return 0


# ─── script ─────────────────────────────────────────────────────────────
def cmd_script(fmt: str, per_niche: int) -> int:
    from src.script import generate_script, script_to_db

    rows = fetch_all(
        """
        SELECT t.id, t.title, t.niche_id FROM bot5_topics t
        WHERE t.status = 'new'
        ORDER BY t.ranked_score DESC
        """
    )
    seen: dict[str, int] = {}
    made = 0
    for t in rows:
        nid = str(t["niche_id"])
        if seen.get(nid, 0) >= per_niche:
            continue
        try:
            s = generate_script(t["title"], fmt=fmt)
            sid = script_to_db(s, topic_id=str(t["id"]))
            execute("UPDATE bot5_topics SET status = 'used' WHERE id = %s", (t["id"],))
            log.info("script.%s -> %s", t["title"][:60], sid)
            seen[nid] = seen.get(nid, 0) + 1
            made += 1
        except Exception as e:  # noqa: BLE001
            log.warning("script.fail topic=%s err=%s", t["id"], e)
    log.info("script.summary made=%d", made)
    return 0


# ─── render ─────────────────────────────────────────────────────────────
def cmd_render(limit: int) -> int:
    from src.tts.edge_tts_pipeline import synthesize_beats
    from src.visual import make_beat_slide, burn_caption_srt
    from src.render import render_short, probe_duration

    rows = fetch_all(
        """
        SELECT s.id AS sid, s.body, s.beats, s.format, t.title, n.slug, n.voice_edge
        FROM bot5_scripts s
        JOIN bot5_topics  t ON t.id = s.topic_id
        JOIN bot5_niches  n ON n.id = t.niche_id
        LEFT JOIN bot5_renders r ON r.script_id = s.id
        WHERE r.id IS NULL AND s.format = 'short'
        ORDER BY s.created_at ASC
        LIMIT %s
        """,
        (limit,),
    )
    for r in rows:
        work = OUTPUT_DIR / str(r["sid"])
        beats = r["beats"] if isinstance(r["beats"], list) else json.loads(r["beats"])
        voice_name = r["voice_edge"] or "en-US-GuyNeural"
        voices = synthesize_beats(beats, voice_name, work / "voice")
        slides = [make_beat_slide(b["beat"], b["text"], work / "slides" / f"{i:02d}.png") for i, b in enumerate(beats)]
        srt = burn_caption_srt(beats, work / "captions.srt")
        out = work / "final.mp4"
        try:
            render_short(slides, voices, srt, out)
            dur = probe_duration(out)
            execute(
                """
                INSERT INTO bot5_renders (script_id, path, duration_sec, width, height)
                VALUES (%s, %s, %s, 1080, 1920)
                """,
                (r["sid"], str(out), dur),
            )
            log.info("render ok script=%s dur=%.1fs", r["sid"], dur)
        except Exception as e:  # noqa: BLE001
            log.warning("render fail script=%s err=%s", r["sid"], e)
    log.info("render.summary rendered=%d", len(rows))
    return 0


# ─── gate ───────────────────────────────────────────────────────────────
def cmd_gate() -> int:
    from src.gate import evaluate
    from src.virality_gate import gate_combined

    rows = fetch_all(
        """
        SELECT r.id AS rid, r.duration_sec, s.beats, s.format, s.hook_text,
               s.body_summary, s.cta, n.slug AS niche_slug, n.virality_threshold
        FROM bot5_renders r
        JOIN bot5_scripts s ON s.id = r.script_id
        JOIN bot5_topics  t ON t.id = s.topic_id
        JOIN bot5_niches  n ON n.id = t.niche_id
        WHERE r.gate_passed = FALSE AND r.gate_score IS NULL
        """
    )
    for row in rows:
        beats = row["beats"] if isinstance(row["beats"], list) else json.loads(row["beats"])
        det = evaluate(beats, float(row["duration_sec"] or 0), fmt=row["format"],
                       threshold=int(row["virality_threshold"]))
        # Combine deterministic + shared.virality LLM gate.
        hook = (row.get("hook_text") or
                (next((b.get("text") for b in beats if b.get("beat") == "hook"), "")))
        combined = gate_combined(
            deterministic_passed=det.passed,
            deterministic_score=det.score,
            niche_slug=row.get("niche_slug") or "wealth",
            platform="youtube_shorts" if row["format"] == "short" else "youtube",
            runtime_sec=int(row.get("duration_sec") or 0),
            hook_text=hook or "",
            body_summary=(row.get("body_summary") or "")[:400],
            audio_is_copyrighted=False,  # Bot 5 uses self-licensed beds
            cta=row.get("cta"),
        )
        reasons = {"deterministic": det.reasons, "combined": combined}
        execute(
            "UPDATE bot5_renders SET gate_passed = %s, gate_score = %s, gate_reasons = %s WHERE id = %s",
            (combined["passed"], combined.get("llm_score") or det.score,
             json.dumps(reasons), row["rid"]),
        )
        log.info("gate render=%s det=%d llm=%s passed=%s",
                 row["rid"], det.score, combined.get("llm_score"), combined["passed"])
    return 0


# ─── queue_upload ───────────────────────────────────────────────────────
def cmd_queue_upload() -> int:
    """For each passed render, create a YT upload row and send an approval card."""
    rows = fetch_all(
        """
        SELECT r.id, t.title
        FROM bot5_renders r
        JOIN bot5_scripts s ON s.id = r.script_id
        JOIN bot5_topics  t ON t.id = s.topic_id
        LEFT JOIN bot5_uploads u ON u.render_id = r.id
        WHERE r.gate_passed = TRUE AND u.id IS NULL
        """
    )
    for row in rows:
        new = fetch_one(
            """
            INSERT INTO bot5_uploads (render_id, platform, status)
            VALUES (%s, 'youtube', 'awaiting_approval') RETURNING id
            """,
            (row["id"],),
        )
        _send_upload_card(str(new["id"]), row["title"])
    log.info("queue_upload.summary queued=%d", len(rows))
    return 0


def _send_upload_card(upload_id: str, title: str) -> None:
    import httpx
    from shared.config import get

    token = get("TELEGRAM_BOT_TOKEN")
    chat = get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        log.warning("telegram not configured; skipping card")
        return
    httpx.post(
        f"https://api.telegram.org/bot{token}/sendMessage",
        json={
            "chat_id": chat,
            "text": f"[BOT5] Upload ready?\n<b>{title[:140]}</b>\nupload_id={upload_id}",
            "parse_mode": "HTML",
            "reply_markup": {
                "inline_keyboard": [[
                    {"text": "✅ Approve", "callback_data": f"b5:ua:{upload_id}"},
                    {"text": "❌ Reject",  "callback_data": f"b5:ur:{upload_id}"},
                ]],
            },
        },
        timeout=15,
    )


# ─── bootstrap ──────────────────────────────────────────────────────────
def cmd_bootstrap() -> int:
    """Insert the 3 default niche rows if they're not already there."""
    seeds_by_niche = _seed_config()
    for slug, cfg in seeds_by_niche.items():
        execute(
            """
            INSERT INTO bot5_niches (slug, title, voice_edge, virality_threshold)
            VALUES (%s, %s, %s, %s)
            ON CONFLICT (slug) DO NOTHING
            """,
            (slug, cfg["title"], cfg["voice_edge"], cfg.get("threshold", 70)),
        )
        log.info("bootstrap niche=%s", slug)
    return 0


# ─── niche config ───────────────────────────────────────────────────────
def _seed_config() -> dict[str, dict]:
    """Seed definitions for the 3 default niches. Edit here, not in SQL."""
    return {
        "mystery": {
            "title": "Unsolved Mystery Files",
            "voice_edge": "en-US-GuyNeural",
            "seeds": ["unsolved mystery", "unexplained disappearance", "cold case"],
            "subreddits": ["UnresolvedMysteries", "mystery"],
            "threshold": 72,
        },
        "space": {
            "title": "Deep Space Daily",
            "voice_edge": "en-US-AriaNeural",
            "seeds": ["space fact", "nasa discovery", "black hole"],
            "subreddits": ["space", "spaceporn"],
            "threshold": 70,
        },
        "money": {
            "title": "Everyday Money Facts",
            "voice_edge": "en-US-JennyNeural",
            "seeds": ["money mistakes", "frugal habits", "credit score tips"],
            "subreddits": ["personalfinance", "Frugal"],
            "threshold": 70,
        },
    }


# ─── main ───────────────────────────────────────────────────────────────
def main() -> int:
    ap = argparse.ArgumentParser(prog="bot5")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sub.add_parser("bootstrap")
    s1 = sub.add_parser("discover")
    s1.add_argument("--niche", default=None)
    s2 = sub.add_parser("script")
    s2.add_argument("--format", default="short", choices=["short", "longform"])
    s2.add_argument("--per-niche", type=int, default=3)
    s3 = sub.add_parser("render")
    s3.add_argument("--limit", type=int, default=5)
    sub.add_parser("gate")
    sub.add_parser("queue_upload")

    args = ap.parse_args()
    if args.cmd == "bootstrap":
        return cmd_bootstrap()
    if args.cmd == "discover":
        return cmd_discover(args.niche)
    if args.cmd == "script":
        return cmd_script(args.format, args.per_niche)
    if args.cmd == "render":
        return cmd_render(args.limit)
    if args.cmd == "gate":
        return cmd_gate()
    if args.cmd == "queue_upload":
        return cmd_queue_upload()
    return 1


if __name__ == "__main__":
    sys.exit(main())
