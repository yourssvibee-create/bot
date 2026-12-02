# Bot 17 — Stock Photo / AI Art

Autonomous stock image residual-income engine. Generates 50–200 Flux images/day in commercial-high-demand niches, auto-uploads to 4 contributor platforms with SEO-optimized titles + keyword sets, drives discovery via user-owned Pinterest / Behance / Instagram.

**Target:** $100–500/mo passive by Feb, $500–2000/mo by end of 2027.

## Marketplaces
Adobe Stock · Shutterstock · Freepik · Pond5 (all free contributor accounts, residual royalties). Revenue per sale: $0.25–$2 per download, $20–$100 per extended license.

## Categories (commercial-high-demand)
- Business / corporate (meetings, laptops, charts, teamwork)
- Lifestyle (fitness, cooking, travel, wellness)
- Isolated objects on white (products, food, tools)
- Abstracts / backgrounds (gradients, textures, patterns)
- Concepts (AI, cybersecurity, sustainability, remote work)

## Guardrails
- `BOT17_UPLOAD_LIVE=false` by default. Publisher raises `PermissionError` unless env true **and** Telegram batch-approval tap recorded.
- Batch approval: Telegram card shows 12-image grid per concept for one-tap approve.
- Hard commercial-safety check:
  - No recognizable people (Flux prompt enforces "faceless" / "back turned" / "generic silhouette")
  - Regex + Groq vision pass on final image for brand logos, trademarks, text artifacts
  - No copyrighted characters
- Rate limiter: Adobe 100/day, Shutterstock 100/day, Freepik 200/day, Pond5 50/day.
- SimHash dedup via `content_varier` — no near-duplicate within 90 days across all platforms.
- Each image must have valid title (≤100 chars), 25–50 keywords, category tag — enforced before upload.

## Image generation — 4 angle types per concept
1. **Hero shot** — subject-focused, shallow depth
2. **Wide/contextual** — subject in environment
3. **Flat lay / top-down** — isolated objects especially
4. **Conceptual / abstract** — metaphor-driven for business/concept categories

Each concept: 4 variants × 2–3 color palettes = 8–12 images.

## 10-step daily pipeline
1. Concept research — 4-source scrape → ranked concept queue
2. Prompt generation — Groq writes Flux prompt per concept × 4 angles × 2–3 palettes
3. Image generation — Flux via HuggingFace at 4K (reuses `HUGGINGFACE_API_KEY`)
4. Upscale pass — Real-ESRGAN if below marketplace minimum
5. Commercial-safety check — regex + Groq vision
6. Metadata — Groq writes title + 40 keywords + category tag per image
7. Telegram batch approval (12-image grid per concept)
8. 4-platform upload (Adobe + Shutterstock + Freepik APIs, Pond5 via FTP)
9. Social promo — Pinterest pin + Behance portfolio + weekly IG curation
10. Royalty poll — daily scrape sales reports, reconcile to Supabase, Telegram weekly digest

## Research — 4 signal sources
| Source | What we pull |
|---|---|
| Shutterstock trending / featured | What buyers search for right now |
| Adobe Stock trending | Same, different buyer pool |
| Pinterest Trends | Visual trend validation |
| Istock / Getty "popular right now" | Enterprise-buyer signals |

Groq scores on: search demand · saturation · commercial safety · lucrative category · Flux generatability (avoid portraits requiring model releases).

## Layout (to be built)
```
src/
  config.py              # require_bot_id({"bot17"}) guard
  orchestrator.py        # 10-step pipeline
  concepts/              # 4-source scraper + Groq scorer
  prompts/               # Flux prompt generator (angle × palette)
  render/                # Flux + Real-ESRGAN upscaler
  safety/                # regex + Groq vision commercial-safety check
  metadata/              # title + 40 keywords + category tag per image
  uploaders/
    adobe.py             # API
    shutterstock.py      # API
    freepik.py           # API
    pond5.py             # FTP
  social/                # Pinterest + Behance + IG promo
  royalties/             # per-platform sales poller + reconciler
sql/
  0001_bot17_tables.sql  # 5 tables
```

## Supabase tables
- `bot17_concepts` — scraped trending concepts with scores
- `bot17_images` — generated images (prompt + category + asset path + variant)
- `bot17_uploads` — one row per (image × platform) with status + marketplace ID
- `bot17_sales` — per-download royalties across platforms
- `bot17_rejected` — audit (platform QA rejects, trademark hits, low scores)

## GHA workflows
- `bot17-nightly.yml` — concept research + generation + upload
- `bot17-sales-poll.yml` — daily royalty tracking across 4 platforms

## Shared infra to reuse
`shared/resilience/` (rate_limiter, error_classifier), `shared/research/` (Firecrawl), `shared/approval_poll_core.py` (`b17:*` callbacks), `shared/notify.py` cards (concept_batch, image_rendered, upload_report, sale_received, royalty_payout), `shared/llm.py`.

## Social promo — user-owned accounts
- **Pinterest** — pin every image with keyword-optimized description + link to Adobe Stock listing (Pinterest-to-stock is the #1 discovery funnel)
- **Behance** — portfolio pages per category, drives enterprise-buyer attention
- **Instagram** — curated best-of weekly
- Reuses Bot 2 distribution patterns — no new accounts to age

## Secrets (new)
```
BOT17_UPLOAD_LIVE=false
BOT17_TELEGRAM_CHAT_ID=<new thread>
BOT17_ADOBE_STOCK_API_KEY
BOT17_ADOBE_STOCK_CONTRIBUTOR_ID
BOT17_SHUTTERSTOCK_API_KEY
BOT17_SHUTTERSTOCK_CONTRIBUTOR_ID
BOT17_FREEPIK_API_KEY
BOT17_POND5_FTP_USER
BOT17_POND5_FTP_PASS
BOT17_PINTEREST_COOKIES_JSON
BOT17_BEHANCE_COOKIES_JSON
BOT17_IG_COOKIES_JSON
```

## Launch timeline
- **Dec 1–5:** scaffold code; apply to all 4 contributor accounts immediately (approval = long pole, 5–10 days)
- **Dec 10:** first batches ready as accounts approve
- **Dec 11+:** 50–100 images/day, scale to 200/day
- **End Dec:** 1000+ live images across 4 platforms
- **Late Jan:** first royalty payout

## 12-step build order
1. Scaffold `bot17-stock/` + `require_bot_id` guard
2. Supabase migration for 5 tables
3. 4-source concept scraper + Groq scorer
4. Flux prompt generator (4 angles × palettes)
5. Flux renderer + Real-ESRGAN upscaler
6. Commercial-safety checker (regex + Groq vision)
7. Metadata generator (title + 40 keywords + category)
8. Telegram batch approval (12-image grid)
9. 4-platform uploaders (3 APIs + 1 FTP)
10. Pinterest / Behance / IG social promo dispatcher
11. Royalty poller + Supabase reconciler
12. GHA workflows + smoke tests
