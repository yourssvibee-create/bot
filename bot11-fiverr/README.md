# Bot 14 — Fiverr Gig Factory

Autonomous Fiverr gig pipeline: research → assurance gate → gig build → order delivery, with social distribution across LinkedIn, Reddit, Pinterest, Instagram, X.

**Status:** Day 12 scaffold. Nothing publishes without a Telegram tap.

## Hard rules

- `BOT11_LISTING_PUBLISH=false` is the default. Code reads it at every publish point via `src.config.listing_publish_enabled()`.
- Every Fiverr gig action and every social post goes through a Telegram approval card first (reuses `shared/approval_poll_core.py`).
- `require_bot_id({"bot11"})` at import time in `src/config.py` — refuses to run under any other bot's context.
- No account creation automation. All 5 social accounts are created manually from the user's home IP, then handed to the bot.

## Layout

```
bot11-fiverr/
├── src/
│   ├── config.py                  # BOT_ID + kill-switch gates
│   ├── research/                  # 8 intelligence sources
│   ├── assurance/                 # scorer + gate + thresholds.yaml
│   ├── gig_builder/               # spec + assets + publisher
│   ├── delivery/                  # 5 order-fulfillment modules
│   ├── distribution/              # 5 platforms, triple-fallback each
│   └── fiverr/                    # seller API + Playwright dashboard
├── landing/                       # Next.js content hub (Vercel)
├── sql/001_bot11_schema.sql       # 8 tables, bot11_* prefix
├── scripts/apply_migration.py     # idempotent schema applier
├── tests/smoke_test.py            # 10-check end-to-end sanity
└── .env.example
```

Shared libraries live at `../shared/`:
- `shared/resilience/` — proxy pool, session store, rate limiter, device profile, error classifier, challenge resolver, account health, backup queue, content varier.
- `shared/research/` — the 8 scrapers, promoted up so other bots can reuse.

## Setup (local)

```bash
cd bot11-fiverr
cp .env.example .env
# fill in DATABASE_URL, TELEGRAM_*, GROQ_API_KEY, HUGGINGFACE_API_KEY, FIRECRAWL_API_KEY
poetry install
poetry run playwright install chromium
poetry run python scripts/apply_migration.py
poetry run pytest tests/ -v
```

## Supabase

Shared project `gatjiwtahvyyovbiwkvk` (same as bot7). Tables prefixed `bot11_*`. See `sql/001_bot11_schema.sql`.

## Telegram

Universal bot `@ominvo_bot7_bot`. Reuses `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID` from other bots (one chat serves all bot approvals; the approval card header prefixes `[BOT11]`).

## Day-by-day

- **Day 12** (scaffold): folders, pyproject, SQL, config, shared/resilience + shared/research skeletons, landing scaffold, smoke test.
- **Day 13**: assurance gate + distribution with triple fallback + gig builder + delivery.
- **Day 14**: orchestrator + GHA workflows + first live research run.

## Credentials TODO

All `BOT11_*` secrets are placeholders. The user provisions:
- Fiverr seller account (24–48h clock on ID verify)
- 5 social accounts (1 per platform, home IP)
- `bot11-challenges@gmail.com` + app password
- Meta developer app token
- Pinterest OAuth app
- Reddit script app (client id + secret)
- Vercel token (for landing deploys)
- 32-byte random for `BOT11_SESSION_ENC_KEY`
