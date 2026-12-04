# Bot 16 — TikTok Shop Affiliate

Industrialized TikTok Shop affiliate operation. Scrapes TTS trending daily, scores 5-axis with Groq, generates 3 angle-videos per product via Bot 5's render stack, posts across TikTok + IG Reels + YouTube Shorts + FB Reels, attributes commissions back to specific posts.

## Guardrails
- `BOT12_POSTING_LIVE=false` by default. Posters raise `PermissionError` unless env true **and** per-video Telegram approval tap (or account `trust_flag=true` after 30-day track record).
- FTC: every caption must contain `#ad` / `#affiliate` / `#sponsored` — hard regex check before upload.
- Rate limit: 30% of each platform's documented max per account per day (default 3).
- No overlap with Bot 5 accounts (cross-table check in scheduler).
- Blocked categories: weapons, medical-claim supplements, financial scams, weight-loss miracle pills (regex + Groq risk score).
- Commission attribution hard-require: unattributable orders are flagged for human review, never dropped silently.

## 5-phase pipeline
1. **Discover** — TTS trending feed (API or Playwright) × 5 markets + 6 hashtag velocity scanners
2. **Score** — Groq 5-axis: commission × velocity × content_gap × virality × risk, 0–100
3. **Generate** — 3 angles (demo / problem-solution / stat-shock) via Bot 5 render modules
4. **Dispatch** — Telegram batch approval per product → 4 posters stagger upload with peak-time
5. **Track** — hourly metrics poll, daily TTS commission reconcile, weekly digest, 7-day loser-kill, winner-amplifier

## Runbook

```bash
cd bot12-tiktok-shop && poetry install
psql "$DATABASE_URL" -f sql/001_bot12_schema.sql
# or: poetry run python scripts/apply_migration.py

poetry run pytest tests/smoke_test.py -v

# commands (all wired to GHA workflow_dispatch)
poetry run python -m src.orchestrator discover
poetry run python -m src.orchestrator score
poetry run python -m src.orchestrator generate
poetry run python -m src.orchestrator dispatch
poetry run python -m src.orchestrator metrics
poetry run python -m src.orchestrator commission
poetry run python -m src.orchestrator learn
poetry run python -m src.orchestrator digest
```

## Flipping live
1. Confirm 3+ Telegram approve taps result in `bot12_videos.status='approved'` but no `bot12_posts` rows (dry run verified).
2. Set repo variable `BOT12_POSTING_LIVE=true`.
3. Approve one video → confirm post lands on all 4 platforms.
4. Walk `bot12_posts` rows the first 24h to spot uploader regressions early.

## Add a new account
Insert into `bot12_accounts (handle, platform, peak_time_hour)`, then capture session cookies via the shared `scripts/session_grab.py` (same helper Bot 5/6 use). Account joins the rotation on the next dispatch tick.

## Dependencies
Bot 5 render pipeline + Bot 6 mobile Playwright wrappers — both imported at runtime via `shared.playwright_base` / `shared.session_store`. If those aren't live yet, the slideshow fallback renderer kicks in so videos still produce.
