# Bot 4 — Dropshipping Engine

Autonomous dropshipping: mine winning products from 8 live signal sources → Groq 5-axis scoring → supplier match (CJ → Printify → Zendrop → AliExpress) → Shopify listing (3× markup) → Vercel landing page → Stripe/Shopify order → Telegram approval → supplier dispatch.

**Status:** Day 1 scaffold (Dec 1). Nothing lists or dispatches without a Telegram tap AND `BOT4_LISTING_LIVE=true` / `BOT4_AUTO_DISPATCH=true`.

## Hard rules

- `BOT4_LISTING_LIVE=false` by default. Publisher reads it at every Shopify write via `src.config.listing_live_enabled()`.
- `BOT4_AUTO_DISPATCH=false` by default. Every order goes to Telegram approval before supplier POST.
- `require_bot_id({"bot4"})` at import time in `src/config.py`.
- Max 3 new listings/day, max 20 Shopify API calls/min (rate-limited via `shared.resilience.rate_limiter`).
- No listing without supplier stock confirmed AND shipping ETA ≤ 7 days.
- Legal-risk regex + Groq classifier rejects patents, trademarks, medical/FDA claims before scoring stage.

## Scope — locked

- **Markets:** US + CA + UK + AU + NZ
- **Price range:** $15–60, 3× markup
- **Storefront:** Shopify Basic on `shop.ominvo.com`
- **Suppliers:** CJ (primary) → Printify (POD) → Zendrop → AliExpress Choice
- **Marketing:** organic only — Bot 2 Social Factory, Bot 5 Faceless, Bot 6 Clipping
- **Checkout:** Stripe (connected)

## Layout

```
bot4-dropship/
├── src/
│   ├── config.py                  # BOT_ID + kill-switch gates
│   ├── discovery/                 # 8 signal sources
│   ├── scoring/                   # Groq 5-axis scorer + legal classifier
│   ├── suppliers/                 # CJ, Printify, Zendrop, AliExpress + matcher
│   ├── copy/                      # product copy per market
│   ├── assets/                    # image + video generator
│   ├── listing/                   # Shopify Admin API publisher
│   ├── landing/                   # Next.js page gen + Vercel deploy
│   ├── orders/                    # Stripe + Shopify webhook listener
│   ├── refunds/                   # refund + dispute watcher
│   ├── approval_handler.py        # b4:* callbacks
│   └── orchestrator.py            # entrypoint
├── sql/001_bot4_schema.sql
├── scripts/apply_migration.py
├── tests/smoke_test.py
└── _github_disabled/workflows/    # bot4-nightly.yml + bot4-order-poll.yml
```

## 9-layer pipeline

1. Opportunity scrape (8 sources, nightly)
2. 5-axis Groq scoring
3. Supplier matching with fallback chain
4. Copy generation per market
5. Asset generation (images + 15s video)
6. Telegram approval
7. Shopify listing publish
8. Vercel landing page deploy
9. Order pipeline — webhook → Telegram → supplier dispatch

## Launch timeline

- **Dec 1–8:** scaffold, dry-run discovery, list 3 test products to Shopify draft
- **Dec 9:** flip `BOT4_LISTING_LIVE=true` — first live products behind Telegram approval
- **Dec 20:** target first sale

## Setup

```bash
cd bot4-dropship
cp .env.example .env
poetry install
poetry run python scripts/apply_migration.py
poetry run pytest tests/ -v
```

## Telegram

Universal bot `@ominvo_bot7_bot` — same `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` as bot5/bot7/bot11. Routing is by `[BOT4]` header + `b4:*` callback prefix; no separate chat or thread.

## Supabase

Shared project `gatjiwtahvyyovbiwkvk` — same `DATABASE_URL` as every other bot. Isolation is by `bot4_*` table prefix (never cross-reads from `bot5_*` / `bot7_*` / `bot11_*`).

## Credentials TODO

Reuses: Groq, Gemini, OpenRouter, HuggingFace, Firecrawl, Vercel, Meta, Reddit.
New: `BOT4_SHOPIFY_ADMIN_TOKEN`, `BOT4_STRIPE_*`, `BOT4_CJ_*`, `BOT4_PRINTIFY_*`, `BOT4_ZENDROP_API_KEY`.
