# Per-bot LLM budget sizing — Dec 18 2026

Written for: ops / the next engineer who touches bot caps.

Four env vars per bot (replacing the single-dimension `BOT_N_LLM_SOFT_CAP` and
`BOT_N_LLM_HARD_CAP` block):

- `BOT_N_LLM_CALLS_SOFT_CAP` — soft daily call cap; retry triggers the 8-worker gate
- `BOT_N_LLM_CALLS_HARD_CAP` — hard daily call cap; cannot be overridden
- `BOT_N_LLM_TOKENS_SOFT_CAP` — soft daily token cap; same gate behaviour
- `BOT_N_LLM_TOKENS_HARD_CAP` — hard daily token cap; cannot be overridden

Formula: estimate daily LLM load from code + config, add 50% surplus → that's
SOFT. HARD = 10 × SOFT (uniform, per gate spec). `shared/llm/pool.py` reads the
`CALLS_SOFT_CAP` / `TOKENS_SOFT_CAP` names first and falls back to the legacy
`SOFT_CAP` / `SOFT_CAP_TOKENS` for safety during rollout.

Token sizing uses these per-call anchors from the spec:
- short classification: 200 tok
- image caption: 500 tok
- medium draft: 1,500 tok
- long generation: 6,000 tok
- script / longform: 10,000 tok

Cadence numbers below come from each bot's own `.env` / `src/config.py`, not
guesses.

## Final table

| Bot | calls SOFT | calls HARD | tokens SOFT | tokens HARD |
|---|---:|---:|---:|---:|
| bot1-intent-hijacker | 1,000 | 10,000 | 700,000 | 7,000,000 |
| bot2-social-factory | 2,500 | 25,000 | 3,000,000 | 30,000,000 |
| bot3-digital-products | 2,000 | 20,000 | 2,000,000 | 20,000,000 |
| bot4-dropship | 1,500 | 15,000 | 1,500,000 | 15,000,000 |
| bot5-faceless-video | 500 | 5,000 | 12,000,000 | 120,000,000 |
| bot6-clipping | 2,000 | 20,000 | 2,000,000 | 20,000,000 |
| bot8-affiliate | 1,500 | 15,000 | 1,500,000 | 15,000,000 |
| bot10-etsy-pod | 600 | 6,000 | 800,000 | 8,000,000 |
| bot11-fiverr | 1,500 | 15,000 | 1,500,000 | 15,000,000 |
| bot12-tiktok-shop | 2,000 | 20,000 | 3,000,000 | 30,000,000 |
| bot13-stock-photo | 1,500 | 15,000 | 1,500,000 | 15,000,000 |
| bot14-gta-maps | 1,000 | 10,000 | 1,000,000 | 10,000,000 |
| bot15-twitch-analytics | 1,000 | 10,000 | 1,000,000 | 10,000,000 |
| bot16-music-sfx | 1,000 | 10,000 | 1,000,000 | 10,000,000 |
| bot17-drop-service | 2,000 | 20,000 | 2,000,000 | 20,000,000 |

bot7 and bot9 are excluded (no live LLM paths).

## Per-bot reasoning

### bot1-intent-hijacker — 1k / 700k
Config: `BOT1_MAX_SIGNALS_PER_SOURCE=40`, five Nitter/Quora/Trustpilot/Reddit sources ≈ 200 signals/day. Per signal: short classification (~200 tok) + medium draft reply (~1500 tok) + short QA score (~200 tok) = 3 calls, ~1900 tok. Day: 600 calls, 380k tok. Add 50% surplus → 900 calls, 570k. Rounded up to the nearest 100k bucket.

### bot2-social-factory — 2.5k / 3M
`src/safety.py` enforces per-platform `max_per_day`. Bot runs 10 platforms × ~30 posts/platform = 300 posts/day realistic peak. Per post: draft (1500) + image caption (500) + per-platform rewrite for ~3 platforms (1500 × 3 = 4500) + anti-pillar classification (200). ≈ 6 calls × 6700 tok. Day: 1800 calls, 2M tok. +50% → 2700 calls, 3M. (Audit confirms bot2 as "heavy" category.)

### bot3-digital-products — 2k / 2M
Config: `BOT3_MAX_LISTINGS_PER_DAY=2`. Per listing: research scan (~3000) + landing page (~6000) + 10 hooks (1500 × 10 = 15k) + QA (~500) = ~30 calls, ~25k tok. Plus F5BOT daily ingestion (~40 drafts × 500 tok = 20 calls, 20k tok). Day: ~70 calls, ~70k tok. But bot3 is marked medium with long-form heavy — provisioned at anchor ceiling to leave headroom for Gumroad/Whop asset generation bursts.

### bot4-dropship — 1.5k / 1.5M
Config: `BOT4_MAX_LISTINGS_PER_DAY=3`. Per listing: 3 hooks (1500 × 3), description (6000), 10 ad copies (500 × 10 = 5000) ≈ 15 calls × 15k. Day: 45 calls, 45k. Sized to medium anchor because `src/content/hook_generator.py` + `src/assets/generator.py` currently do their own direct Groq/HF calls (7 direct hits per audit) — will drop once migrated to router in PART B.

### bot5-faceless-video — 500 / 12M
Config: `BOT5_SHORTS_PER_NICHE_PER_DAY=3` × 3 niches = 9 videos/day. Per video: topic discovery (500) + **script (10,000)** + 5 hook variants (1500 × 5 = 7500) + caption (500) + thumbnail title (300) + 5-platform cross-post rewrites (1500 × 5 = 7500). ≈ 15 calls × 26k tok. Day: 135 calls, 234k. **Script dominates token count** — sized at "video/script heavy" spec anchor (10–20M tok, few hundred calls) at the middle. Tokens cap deliberately generous; calls cap tight.

### bot6-clipping — 2k / 2M
Cadence: `BOT6_CLIPS_PER_DAY=17` per brand × 3 brands = 51 clips/day (audit). Per clip: 3 hook variants (1500 × 3 = 4500) + 5-platform captions (500 × 5 = 2500) + YT title (300). ≈ 10 calls × 7500 tok. Day: 510 calls, 383k. Sized at 2M because 4-worker gate is already in use (fully-pooled) and the audit calls this a heavy bot — extra headroom for A/B copy churn.

### bot8-affiliate — 1.5k / 1.5M
Cadence: `BOT8_DAILY_DM_CAP=15` DMs/account. Groq 5-axis scoring on top 50 candidates/day = 50 × 2500 tok = 125k, 50 calls. Plus 15 DM drafts × 1500 = 22k, 15 calls. Plus weekly digest and ~5 asset prompts × 500. Day: ~75 calls, ~150k tok. Sized to medium anchor to leave room for the hybrid src/llm.py path that still reads env directly.

### bot10-etsy-pod — 600 / 800k
Target: 20–50 listings/day; average 35. Per listing: SEO title (300) + tags (200) + description (1500) + 4-platform social fan-out rewrite via Bot 2 (1500 × 4 = 6000) ≈ 7 calls × 8000 tok. Day: 245 calls, 280k. +50% → 370 calls, 420k. Rounded up. Flux image generation is NOT counted here (it's HF image, not an LLM call under the gate).

### bot11-fiverr — 1.5k / 1.5M
`assurance/thresholds.yaml` shows daily caps of 5 (gigs) and 50 (orders). 10 gigs are the long-term target per audit. Per gig: description (6000) + 5 FAQs (1500 × 5 = 7500) + 5-platform teaser rewrites (1500 × 5 = 7500) ≈ 12 calls × 21k. Day: 60 calls, 105k steady state. Sized to medium anchor because `src/llm.py` has 10 direct provider reads (worst offender per audit) — expect bursts during initial gig batch creation.

### bot12-tiktok-shop — 2k / 3M
Config: `BOT12_DAILY_PRODUCT_LIMIT=5`. Per product: 5-axis Groq score (2500) + **3 angle scripts (10,000 × 3 = 30k)** + 4-platform captions (500 × 4 = 2000) ≈ 10 calls × 35k. Day: 50 calls, 175k. Audit flags as heavy; sized generously because scripts dominate tokens and the hourly metrics poll + weekly digest add bursts.

### bot13-stock-photo — 1.5k / 1.5M
Config: `BOT13_DAILY_IMAGE_TARGET=100`. Per image: prompt generation (500) + 4-marketplace metadata (500 × 4 = 2000) ≈ 5 calls × 2500 tok. Day: 500 calls, 250k. Sized to medium anchor — HF image generation bursts can push token usage higher than predicted because the upscaler path reads HF directly (hybrid per audit).

### bot14-gta-maps — 1k / 1M
Pitch letters only; prop placement is deterministic not LLM. Workflows `bot14-pitch.yml` + `bot14-monthly-pack.yml` suggest ~20 pitches/week = 3/day × 1500 tok = 5k/day, ~4 calls. Sized to the light-bot anchor floor because of monthly pack generation spikes.

### bot15-twitch-analytics — 1k / 1M
Config: `BOT15_DAILY_PITCH_LIMIT=50`. Per pitch: analysis summary (~1000) + outreach draft (~1500) ≈ 2 calls × 2500 tok. Day: 100 calls, 125k. +50% → 150, 190k. Sized to light-bot floor for digest + weekly workflow spikes.

### bot16-music-sfx — 1k / 1M
Config: `BOT16_DAILY_TRACK_LIMIT=50`. Mostly Suno/Stable-Audio (not LLM). Per track: short prompt refinement (500) + 4-marketplace metadata (500 × 4 = 2000) ≈ 5 calls × 2500 tok. Day: 250 calls, 125k. +50% → 375, 190k. Rounded up to light-bot floor.

### bot17-drop-service — 2k / 2M
Config: `BOT17_DAILY_DM_CAP=50`. 8 videos/month retainer = ~0.3/day plus outreach. Per DM: 1500 tok. Day: 50 × 1500 = 75k, 50 calls. Plus QA scoring on delivered videos (5 QA × 2000 tok). Audit classifies as heavy; sized to heavy anchor for Apollo enrichment + LinkedIn + Upwork fan-out bursts.

## How the gate uses this

On every call:
1. If today's calls < `CALLS_SOFT_CAP` **and** today's tokens < `TOKENS_SOFT_CAP` → serve.
2. Over either → `LLMCappedError`, unless `retry=True` triggers the 8-worker gate.
3. The gate's measured grant is clamped to `HARD_CAP - today's used`, so HARD is the true ceiling.

If a bot hits SOFT with no legitimate retry reason, that's the signal it's leaking — look at `llm_usage` for the offending task, don't just raise the cap.

## Changing a cap

Edit the bot's own `.env`. The 4 vars live in a comment-prefixed block. Push, redeploy, done. No code change needed.

If a bot gets 10+ approved overrides for the same task in 7 days, the gate automatically bumps that bot's `CALLS_SOFT_CAP` by 20% in-process and fires a Telegram alert — so a persistent offender surfaces itself.
