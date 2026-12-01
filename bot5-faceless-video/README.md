# Bot 5 — Faceless Video Factory

Autonomous faceless-video pipeline across 3 niches: topic discovery → script → TTS → visual assembly → render → virality gate → thumbnail → Telegram approval → publish (YouTube Shorts + long-form, plus cross-posts).

**Status:** Day 1 scaffold (Dec 1). Nothing uploads without a Telegram tap AND `BOT5_POSTING_LIVE=true`.

## Hard rules

- `BOT5_POSTING_LIVE=false` is the default. Code reads it at every upload point via `src.config.posting_live_enabled()`.
- Every upload (Short or long-form) and every cross-post goes through a Telegram approval card first (reuses `shared/approval_poll_core.py`). Callback prefix: `b5:*`.
- `require_bot_id({"bot5"})` at import time in `src/config.py` — refuses to run under any other bot's context.
- Virality-rule gate is a hard check between render and publish. A video below the per-niche threshold is rejected, never queued.
- No account creation automation. 12 accounts (3 YT + cross-post set) are created Dec 10 from home IP, aged 10 days with manual organic smoke posts, then handed to the bot on Dec 20.

## Launch timeline

- **Dec 1–9**: scaffold, dry-run on one test channel per niche, virality gate green on 10/10 samples.
- **Dec 10**: create 12 real accounts (parallel with Bot 6 batch), apply for AdSense immediately on YT channels.
- **Dec 10–19**: 10-day aging, manual organic smoke posts to warm accounts.
- **Dec 20**: flip `BOT5_POSTING_LIVE=true`, first live uploads.

## Layout

```
bot5-faceless-video/
├── src/
│   ├── config.py                  # BOT_ID + kill-switch gates
│   ├── discovery/                 # topic ranking per niche
│   ├── script/                    # virality-beat enforced generator
│   ├── tts/                       # edge-tts (shorts) + XTTS-v2 (long-form)
│   ├── visual/                    # assembly + caption burn-in
│   ├── render/                    # ffmpeg render pipelines
│   ├── gate/                      # virality-rule hard check
│   ├── thumbnail/                 # factory + CTR rotation
│   ├── approval/                  # Telegram cards (b5:* callbacks)
│   └── publish/                   # YT Data API + mobile Playwright wrappers
├── sql/                           # bot5_* schema (7 tables, step 2)
├── scripts/apply_migration.py
├── tests/smoke_test.py            # 10-check end-to-end sanity (Bot 14 pattern)
└── .env.example
```

Shared libraries at `../shared/` (approval core, resilience, research scrapers).

## Build order

1. Scaffold + `require_bot_id` guard + README ← **this commit**
2. Supabase migration for 7 new tables
3. Topic discovery + ranking per niche
4. Script generator with virality beat enforcement
5. Edge-TTS short pipeline (prove end-to-end first)
6. XTTS-v2 long-form voice pipeline
7. Visual assembly + caption burn-in
8. Render pipeline (shorts + long-form)
9. Virality-rule gate (hard check)
10. Thumbnail factory + CTR rotation
11. Telegram approval cards (`b5:*` callbacks)
12. Publisher + mobile Playwright wrappers + YT Data API upload
13. GHA workflows + metrics poller
14. Smoke tests (10 checks, Bot 14 pattern) — all green before Dec 10

## Setup (local)

```bash
cd bot5-faceless-video
cp .env.example .env
# fill in DATABASE_URL, TELEGRAM_*, YT_*, and voice/model keys
poetry install
poetry run python scripts/apply_migration.py   # after step 2
poetry run pytest tests/ -v
```

## Supabase

Shared project `gatjiwtahvyyovbiwkvk`. Tables prefixed `bot5_*`. See `sql/001_bot5_schema.sql` (step 2).

## Telegram

Universal bot `@ominvo_bot7_bot`. Reuses `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Approval card header prefixes `[BOT5]`; all callback IDs begin `b5:`.

## Decisions

- **Voices**: neutral AI samples per niche generated in-pipeline (Edge-TTS + XTTS-v2 defaults).
- **AdSense**: fresh YT channels created Dec 10; AdSense application same day.
- **Render runner**: deferred — infra choice pasted later.

## Credentials TODO

All `BOT5_*` secrets are placeholders. The user provisions:
- 3 YouTube channels (Dec 10, home IP, aged 10 days)
- 9 cross-post accounts (TikTok, IG Reels, Shorts mirrors)
- YT Data API OAuth client (per channel)
- 32-byte random for `BOT5_SESSION_ENC_KEY`
