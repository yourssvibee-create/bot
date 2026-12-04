# Bot 13 — Etsy POD Distribution Voice Pack

Status: scope locked 2026-12-04. Pre-launch; all social fan-out dry-runs until `BOT13_SOCIAL_LIVE=true`.

## What Bot 13 is

Flux generates POD designs → Printify renders product mockups (shirts/mugs/totes/posters) → Etsy listing is published with SEO title/tags/description → listing is fanned to Pinterest (primary) + IG/TikTok/X/FB via Bot 2 Social Factory for discovery traffic.

**Monetization:** Etsy sales + Etsy SEO organic + Pinterest discovery funnel.

**Niches:** pet names · sports teams · hobbies · memes · Christian · retirement · mom gifts.

## Voice — the one rule

Let the product speak. The design is the content. Never over-narrate the gift idea.

Three rules every post must pass:

1. **Keyword front-loaded** — title must put the Etsy SEO keyword in the first **30 characters** (Pinterest mobile feed cuts between 30–50; 30 is the safe floor).
2. **Real Printify mockup, NOT raw Flux design** — stock-flat AI designs read as slop and cost 30–50% CTR per internal handoff research. The product IS the content; show it ON a shirt/mug/etc. Hard gate at `pinterest_mockup_router`.
3. **Occasion + recipient in the hook** — "Golden Retriever Dad Mug" beats "Dog Mug". Specificity wins POD.

**Register:** warm, gift-giving tone. Never clever/snarky unless the niche is meme-based. Mom/retirement/Christian niches require sincere tone; meme niche allows cheek.

## Per-platform rules

### Pinterest (PRIMARY — highest POD conversion)

Spec (locked per Day 14 handoff):

- Format: 2:3 vertical, 1000×1500 px
- Image: real Printify mockup — NOT raw Flux stock (hard gate)
- Title: keyword in first 30 chars; full title up to 100 chars
- Description: 150–300 chars, leading with keyword, natural prose
- Hashtags: 2–5 (Pinterest penalizes hashtag spam)
- Link: direct to Etsy listing (never shop homepage)
- Rich Pins: one-time Etsy-domain claim at launch (not a per-pin toggle — see launch gates)
- Posted via Bot 2 Pinterest Business account

**Pin volume per listing: 4 pins baseline, +1 if winner.** Cadence is Day 0/3/7/14 (+Day 14 secondary board only if winner). This matches the cadence math; the previous "5–10 pins" line was aspirational — single-account rate limits don't support it at scale.

**Daily pin cap (single account): 10/day.** There is no official Pinterest number; vendor heuristics cluster at 5–15 for a mature Business account. We start at 10/day and only raise after 30 days of clean activity (no spam flags, no domain blocks). A second account (user-owned) is a Month 2 decision, not Month 1.

Title templates (keyword in first 30 chars):

```
Dog Dad Mug - Golden Retriever Fathers Day Gift - 11oz Ceramic
Nurse Retirement Gift - Funny Mug for Coworker Leaving
Boxer Mom Shirt - Dog Mom Mothers Day Tee
```

Description template:

```
[Keyword phrase]. [What it is + specific recipient]. [Material/size one-liner].
Perfect for [occasion]. Ships from [US/CA/UK] in [X–Y days].
Shop more [niche] designs → {ETSY_SHOP_URL}
```

### Instagram (secondary — via Bot 2)

- Carousel (3–5 slides): slide 1 = hero mockup, slides 2–4 = variants, slide 5 = "shop link in bio"
- OR Reel (15–30s): fast-cut of **3–5 mockup renders** (not raw designs; each mockup counts against Printify render quota) with trending audio at −18 dB, text overlay per slide
- Caption: 1-line hook → 2–3 sentences (sincere for mom/retirement, cheeky for memes) → "Shop → link in bio" → full collection → up to 15 hashtags

### TikTok (tertiary — via Bot 2)

- 15–30s vertical. Hook in 2 seconds ("Looking for a gift for [recipient]?" / "This mug is selling like crazy").
- Content: 3–5 mockup renders in quick cuts (mockups only — no raw Flux); OR Printify unboxing-style pan.
- Trending audio mandatory at −18 dB. Max 5 hashtags.

### X / Twitter (minimal — via Bot 2)

- Single tweet + mockup image. 1 Bot 13 tweet/day cap.
- Copy: `[Design + recipient] — now live on Etsy. [Etsy link]`

### Facebook (minimal — via Bot 2)

- Marketplace listings where region allows; mockup + title + Etsy link in description.
- **Group sharing: allowlist only.** Table `bot13_fb_group_allowlist` holds pre-approved `(group_id, shop_links_allowed=true)` rows. No runtime judgment calls — if the group isn't in the table, the post is blocked.

## Etsy listing itself (SEO voice)

**Title (140 chars):** `[Primary keyword phrase] - [Recipient] - [Occasion] - [Product + spec]`

**Description — 3 sections:**

1. 2–3 sentences: what it is, who it's perfect for, specific recipient + occasion.
2. Specs: material, size, printing method, care, variants.
3. Shipping + shop links:
   - Ships from [country] in [X–Y days]
   - Pairs well with [related design link]
   - Shop more [niche] designs: {ETSY_SHOP_URL}

**Tags (13/13 — all slots used):**

- 1–2: exact primary keyword
- 3–5: recipient + occasion variants
- 6–9: niche descriptors
- 10–13: product-type + style variants

## Anti-pillars

- Never raw Flux design as the Pinterest pin — always Printify mockup.
- Never trademark violations. Gate = regex + Groq vision + **human-review queue** for the top 10% confidence-ambiguous cases. One false negative on a Disney mug is an account ban.
- Never Disney/Marvel/sports-league/branded IP (filtered at design-prompt stage).
- Never generic titles ("Cool Dog Mug").
- Never >5 hashtags on Pinterest.
- Never duplicate designs within 60 days. SimHash Hamming distance **< 8** → reject.
- Never post to Pinterest without a direct Etsy listing URL.
- Never claim shipping/return features Printify doesn't expose via API.
- Never cross-post to @omin_vo. POD audience is unrelated to the review-mgmt tool. (Unlike Bot 6, which does cross-post viral clips.)

## Account separation + routing

- Pinterest = user-owned Pinterest Business (shared with Bot 17 Stock Photo per inventory).
- IG/TikTok/X/FB = Bot 2 shared accounts.
- Etsy shop = user's Etsy shop (one-time manual connect to Printify).

**Shared rate pool with Bot 1/2/8/9 — Bot 13's dedicated daily slots:**

| Platform | Pool total/day | Bot 13 slot |
|---|---|---|
| Pinterest | 10 (single account, Month 1) | 10 (Bot 13 owns the Pinterest pool) |
| Instagram | 4 | 1 |
| TikTok | 4 | 1 |
| X | 2 | 1 |
| Facebook | 2 | 1 |

Bot 13 competes with other bots FIFO only on overflow; its dedicated slot is reserved.

## Pin cadence per listing

| Day | Action |
|---|---|
| 0 | 1 Pinterest pin (primary niche board) + 1 IG carousel OR 1 TikTok reel + 1 X tweet |
| 3 | 1 Pinterest pin (occasion board) — same mockup, different title angle |
| 7 | 1 Pinterest pin (style board) — styled flatlay mockup |
| 14 | Winner only: 1 Pinterest pin to secondary niche board |
| 30 | Loser check (see below) |

**Baseline per listing = 3 pins; winner = 4 pins.** This supersedes the earlier "5–10" claim.

## Winner / loser rules

- **Loser** (0 sales **AND** <500 pin impressions in 60 days): auto-delist from Etsy, kill associated pins, mark angle as cold in `bot13_angle_performance`. Window is 60 days not 30 — Etsy SEO indexing typically takes 60–90 days.
- **Winner** (3+ sales in 60 days): generate 5 variants in same niche, 3 more Pinterest pins per variant, 1 IG carousel repost.
- **Viral winner** (10+ sales in 60 days): **replaces** (not stacks on) the winner rule — generate full 10–20-design collection + 1 TikTok reel. If a design crosses 3 then 10 within the same 60-day window, only the viral treatment runs.

**Pin cleanup on delist:** `pin_cadence.py` must mark pins for soft-delete (not hard, in case Etsy re-indexes a republished listing) when the Etsy listing is delisted.

## Cost ceiling (pre-launch gate)

Per-listing budget cap: **$0.35** (Flux design + Printify mockup renders + Groq calls combined). Enforced in `orchestrator.py` — listings exceeding the cap are rejected before publish. Monthly cap: **$75** Month 1, re-review before Month 2 scale-up.

## Success metric

- **Month 1 (Dec 2026):** 100–200 listings live, 5–10 Pinterest boards populated, first sales within 7–14 days of first listings.
- **Month 3 (Feb 2027):** 500+ listings live, 10 Pinterest pins/day sustained (single account), $200–500/mo Etsy revenue. (Earlier claim of 30–50 pins/day required multi-account; deferred to Month 4+.)
- **Month 6 (May 2027):** 1,500+ listings, $500–2k/mo Etsy revenue, winners compounding via Etsy SEO.

## Launch gates (do NOT flip `BOT13_SOCIAL_LIVE=true` until all pass)

1. Pinterest Business account verified + 5–10 niche boards created (user action: Golden Retrievers, Dog Moms, Retirement Gifts, Mom Gifts, Nurses, etc.).
2. Rich Pins **one-time domain claim** verified on the Etsy shop URL (not per-pin).
3. Printify mockup renderer tested — rejects raw Flux design on hard gate.
4. First 10 listings reviewed in Telegram with full pin/caption previews.
5. Trademark checker tested against 20 synthetic designs including real brand attempts (must block all; human-review queue wired for ambiguous cases).
6. `bot13_fb_group_allowlist` seeded with ≥3 pre-approved groups per niche, or FB group sharing disabled at flag.
7. Etsy shop slug (`ETSY_SHOP_URL`) populated in config — no templates with literal `{ETSY_SHOP_URL}` may ship.
8. Cost-ceiling enforcement verified in a dry-run batch of 20 listings — zero exceed $0.35.

## Modules to wire

- `src/social/pinterest_pin_generator.py` — Groq-generated title (keyword in first 30 chars), description (150–300 chars), 2–5 hashtag selection, 3–4 pins per listing across 2–3 boards.
- `src/social/pinterest_mockup_router.py` — hard-rejects raw Flux as pin image; requires Printify mockup.
- `src/social/ig_carousel_generator.py` — 3–5 slide carousel with hero mockup + variants + shop CTA.
- `src/social/tiktok_reel_generator.py` — 15–30s template, trending-audio router at −18 dB, 2-second hook, mockups-only.
- `src/social/x_post.py` — 1/day cap, mockup + link.
- `src/social/fb_marketplace_poster.py` — Marketplace + group sharing gated by `bot13_fb_group_allowlist`.
- `src/scheduler/pin_cadence.py` — Day 0/3/7/14/30 scheduling + soft-delete on delist.
- `src/winners/performance_tracker.py` — 60-day thresholds; viral replaces winner.
- `bot2/validators/anti_pillar_check.py` — add `pod_mode` flag: mockup check, hashtag cap, trademark re-check, title specificity.

## Open questions (answered with defaults — flip if wrong)

- **Etsy shop slug:** stored as `ETSY_SHOP_URL` env var. **Needs user to set at launch.**
- **Pinterest ramp:** single Business account for Month 1–3, re-evaluate multi-account at Month 4.
- **Shared IG/TT pool:** Bot 13 has 1 dedicated slot per platform per day; competes FIFO only on overflow.
