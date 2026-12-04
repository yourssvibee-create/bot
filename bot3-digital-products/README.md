# Bot 3 — Digital Product Factory

Research-first digital product engine. Scrapes 7 marketplaces for proven winners, generates better versions (ebooks, Notion templates, UI kits, prompt packs, Canva templates, courses) with AI covers + promo videos, prices lucratively across 3 tiers, and auto-publishes to 3 marketplaces. 1 new product every 3–5 days.

**Status:** Day 1 scaffold (Dec 1). Nothing lists without a Telegram tap AND `BOT3_LISTING_LIVE=true`.

## Hard rules

- `BOT3_LISTING_LIVE=false` by default. Publisher reads it at every marketplace write via `src.config.listing_live_enabled()`.
- `require_bot_id({"bot3"})` at import time in `src/config.py`.
- Max 2 listings/day across all marketplaces.
- SimHash de-duplication — no duplicate product within 30 days.
- Every generation goes through a Telegram approval card (cover + first page + price tier) before any marketplace API call.

## Pipeline (6 generation steps)

1. Niche research — Groq extracts features/pain/gaps from top 10 sellers
2. Content generation — structured like a Curry book (hook / 5–7 chapters / action steps / resources)
3. Visual assets — Flux cover + Pillow internal graphics + Wan 3.0 promo video
4. Assembly — pdfkit for PDFs, python-pptx for Notion exports, zip bundler for multi-file
5. Pricing — 3 tiers (basic / standard / premium) from competitor analysis
6. Listing copy — marketplace-optimized title/bullets/description/SEO per marketplace

## Marketplaces (3 per product)

Gumroad → Whop → Lemon Squeezy. All 3 behind a single Telegram approval.

## Research sources (7)

Gumroad Discover · Whop Marketplace · Lemon Squeezy Explore · Etsy digital · Envato trending · Product Hunt · Reddit + F5Bot alerts.

## Layout

```
bot3-digital-products/
├── src/
│   ├── config.py                  # BOT_ID + kill-switch gates
│   ├── discovery/                 # 7 research sources
│   ├── scoring/                   # Groq 5-axis scorer
│   ├── research/                  # niche deep-dive (feature/pain/gap)
│   ├── content/                   # Curry-book content generator
│   ├── assets/                    # cover + internal + promo video
│   ├── assembly/                  # pdfkit + python-pptx + zip
│   ├── pricing/                   # 3-tier pricing engine
│   ├── publish/                   # gumroad / whop / lemonsqueezy
│   ├── f5bot/                     # IMAP alert ingester + reply approval
│   ├── sales/                     # sales + review poller
│   ├── approval_handler.py        # b3:* callbacks
│   └── orchestrator.py            # entrypoint
├── sql/001_bot3_schema.sql
├── scripts/apply_migration.py
├── tests/smoke_test.py
└── _github_disabled/workflows/    # bot3-nightly.yml + bot3-sales-poll.yml
```

## Shared infra

- **Supabase:** `gatjiwtahvyyovbiwkvk` — same `DATABASE_URL` as every other bot. Isolation by `bot3_*` table prefix.
- **Telegram:** `@ominvo_bot7_bot` — same `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` as bot4/bot5/bot7/bot11. Routing by `[BOT3]` header + `b3:*` callback prefix.
- `shared/resilience/` — proxy_pool, rate_limiter, error_classifier
- `shared/research/` — Firecrawl, trends scrapers
- `shared/approval_poll_core.py` — registers `b3:*` callbacks

## Launch timeline

- **Dec 1–8:** scaffold, dry-run 7-source research, generate 1 test product end-to-end to Gumroad draft
- **Dec 9:** flip `BOT3_LISTING_LIVE=true` — first live product behind Telegram approval
- **Target:** 8 products live by end Dec

## Setup

```bash
cd bot3-digital-products
cp .env.example .env
poetry install
poetry run python scripts/apply_migration.py
poetry run pytest tests/ -v
```

## Credentials TODO

Reuses: Groq, Gemini, OpenRouter, HuggingFace, Firecrawl, Reddit (from Bot 7).
New: `BOT3_GUMROAD_API_KEY`, `BOT3_WHOP_API_KEY`, `BOT3_LEMONSQUEEZY_API_KEY`, `BOT3_F5BOT_IMAP_*`.
