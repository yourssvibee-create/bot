# Bot 13 — Etsy POD Factory

Autonomous print-on-demand engine. Generates niche designs with Flux, mocks onto Printify products, auto-lists on Etsy with SEO titles/tags, routes orders back to Printify. Fans listings to Pinterest + IG + TikTok + X + FB via Bot 2 Social Factory.

- **Target:** 20–50 live listings/day after dedup + QA; 500+ by end Feb
- **Products:** t-shirts (primary) + mugs + totes + posters + stickers
- **Markets:** US + CA + UK + AU + NZ
- **Pricing:** $18–35

## Kill-switches

- `BOT13_LISTING_LIVE=false` — publisher raises `PermissionError` unless true AND Telegram tap
- `BOT13_SOCIAL_LIVE=false` — social fan-out dry-runs until true
- `BOT13_AUTO_APPROVE=false` — every design hits Telegram card first
- `BOT13_DRY_RUN=true` — default; flip to `false` in nightly workflow

## 9-step pipeline

1. **Niche select** → `research.niche_queue.next_niche()`
2. **Angle + prompt** → `design.prompt_gen` (Groq)
3. **Design gen** → `design.flux_client` (HF Flux, 4500×5400 PNG)
4. **Trademark check** → `design.trademark` (regex + Groq vision)
5. **Mockup** → `printify.product_builder` (shirt + mug + tote + poster)
6. **Telegram approve** → `approval_handler`
7. **Etsy listing** → `etsy.publisher`
8. **Order poll** → `orders.poller` every 15 min → Printify dispatch
9. **Metrics** → kill under-performers @ 30 days, double down on winners

## Workflows

- `.github/workflows/bot13-nightly.yml` — design gen + listing push (04:30 UTC)
- `.github/workflows/bot13-order-poll.yml` — order sync every 15 min
- `.github/workflows/bot13-social-fanout.yml` — Pinterest/IG/TikTok fan-out every 2h

## Tables

`bot13_niches` · `bot13_designs` · `bot13_listings` · `bot13_orders` · `bot13_rejected` · `bot13_keywords` · `bot13_social_posts`

See `sql/schema.sql`.
