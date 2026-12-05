# Day 16 API audit — per-bot credential inventory

**Scope note (reconciliation).** The prompt listed bots `1,2,3,4,5,6,7,8,9,13,14,16,17,18,19,20,21` and said "exclude dropped bot10/11/12/15." Reality on disk is **17 contiguous folders `bot1-…` through `bot17-…`** — no `bot18`–`bot21` exist, and `bot10`/`bot11`/`bot12`/`bot15` are present, not dropped. The user-memory renumber note (`bot13→10, …, bot20→16`) appears to have *already* been applied in the folder tree. I audited the 17 live folders as they exist today and used folder numbers for all headings. Priority order below follows the intent of the prompt, mapped onto real folders.

Masking rule: `HAVE (masked: <first8>…<last4>, len=N)` is applied to keys that are non-empty and not a literal placeholder. Where values are literal `TODO_*`, `REPLACE_ME`, `your-…`, or empty, status is `PLACEHOLDER` or `MISSING`.

---

## Fleet summary

- **Total unique env vars across fleet (.env.example union):** ~170
- **Unique GHA secret names referenced:** 156
- **Bots whose local `.env` is fully populated (no obvious placeholders):** 2 (`bot1`, `bot2`)
- **Bots whose local `.env` is partially populated (some real, shared-infra blank):** 4 (`bot6`, `bot8`, `bot11`, `bot12`) — note 8/11/12 reuse Bot 14 scope block (see §Dec 4 notes)
- **Bots whose local `.env` is entirely `TODO_` placeholders:** 1 (`bot17`)
- **Bots whose local `.env` has shared infra (DB/Supabase/Telegram) blank and most bot-specific keys set:** `bot3`, `bot4`, `bot5`, `bot7`
- **Bots with no `.env` at all (only `.env.example`):** `bot9`, `bot10`, `bot13`, `bot14`, `bot15`, `bot16`

### Shared across many bots

| Env var | Bots that import it | Status (central .env) |
|---|---|---|
| `GROQ_API_KEY` | 1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 14, 15, 16, 17 | real in bot1/2/6/8/11/12; placeholder/missing elsewhere |
| `GEMINI_API_KEY` | 1, 2, 17 (+ `BOTn_GEMINI_API_KEY` namespaced for bot5/6/8/11) | real in bot1/2; TODO in bot17 |
| `OPENROUTER_API_KEY` | 1, 2, 14, 15, 16, 17 (+ namespaced for 5/6/8/11/12) | real in bot1/2; TODO in bot17 |
| `NVIDIA_API_KEY` | 1, 2 | real in bot1/2 |
| `HUGGINGFACE_API_KEY` | 3, 4, 5, 6, 8, 10, 11, 12, 13, 16 | missing everywhere |
| `FIRECRAWL_API_KEY` | 3, 4, 5, 6, 8, 10, 11, 12, 13, 16 | real in bot6/8/11/12; missing in 3/4/5 |
| `SUPABASE_URL` / `SUPABASE_ANON_KEY` / `SUPABASE_SERVICE_ROLE_KEY` | all except bot9 | real in bot1/2/6/8/11/12/17; missing/placeholder elsewhere |
| `DATABASE_URL` | all except bot9 | same as above |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` | all 17 | real in bot1/2/6/8/11/12/17 |
| `HUNTER_API_KEY` | 1, 7 | real in bot1 |
| `PIXABAY_API_KEY` | 2, 5, 11, 12 | real in bot2 only |
| `RESEND_API_KEY` | 17 (+ namespaced for 14/15) | real in bot17 |

---

## Per-bot tables (launch-priority order: 2, 1, 14, 4, 5, 6, 8, 9, 13, 16, 17, 3, 7)

Bots the prompt named that don't exist on disk (`bot18`, `bot19`, `bot20`, `bot21`) are listed at the end with "N/A — folder not present."

### Bot 2 — social-factory

| Env var | Purpose | Req/Opt | Status | Notes |
|---|---|---|---|---|
| `SUPABASE_URL` | DB | Required | HAVE (len=40) | |
| `SUPABASE_ANON_KEY` | DB | Required | HAVE (len=208) | |
| `SUPABASE_SERVICE_ROLE_KEY` | DB admin | Required | HAVE (len=219) | |
| `GROQ_API_KEY` | LLM | Required | HAVE (len=56) | |
| `GEMINI_API_KEY` | LLM | Required | HAVE (len=53) | |
| `NVIDIA_API_KEY` | LLM | Required | HAVE (len=70) | |
| `OPENROUTER_API_KEY` | LLM | Required | HAVE (len=73) | |
| `HUGGINGFACE_API_TOKEN` | image gen | Optional | HAVE | |
| `TELEGRAM_BOT_TOKEN` / `TELEGRAM_CHAT_ID` | alerts | Required | HAVE | |
| `REDDIT_CLIENT_ID` / `_CLIENT_SECRET` / `_USERNAME` / `_PASSWORD` | Reddit posting | Required | HAVE | |
| `X_API_KEY` / `X_API_SECRET` / `X_ACCESS_TOKEN` / `X_ACCESS_SECRET` | Twitter/X v2 | Required | HAVE | |
| `X_USERNAME` / `X_PASSWORD` | fallback browser | Optional | HAVE | |
| `META_APP_ID` / `META_APP_SECRET` / `META_ACCESS_TOKEN` | FB/IG Graph | Required | HAVE | |
| `INSTAGRAM_USERNAME` / `INSTAGRAM_PASSWORD` | IG fallback | Optional | HAVE | |
| `FACEBOOK_EMAIL` / `FACEBOOK_PASSWORD` / `FACEBOOK_PAGE_NAME` | FB fallback | Optional | HAVE | |
| `LINKEDIN_ACCESS_TOKEN` / `LINKEDIN_EMAIL` / `LINKEDIN_PASSWORD` / `LINKEDIN_URL` | LinkedIn | Required | HAVE | |
| `MEDIUM_USERNAME` / `MEDIUM_PASSWORD` | Medium | Required | HAVE | |
| `PINTEREST_ACCESS_TOKEN` + `PINTEREST_USERNAME` / `_PASSWORD` | Pinterest | Required | HAVE | |
| `TIKTOK_CLIENT_KEY` / `_CLIENT_SECRET` / `TIKTOK_USERNAME` / `_PASSWORD` | TikTok | Required | HAVE | |
| `BLUESKY_HANDLE` / `BLUESKY_APP_PASSWORD` | Bluesky | Required | HAVE | |
| `QUORA_USERNAME` / `QUORA_PASSWORD` | Quora | Required | HAVE | |
| `NEXTDOOR_EMAIL` / `NEXTDOOR_PASSWORD` | Nextdoor | Required | HAVE | |
| `YOUTUBE_CLIENT_ID` / `_CLIENT_SECRET` / `_REFRESH_TOKEN` / `YOUTUBE_CHANNEL_NAME` | YouTube | Required | HAVE | |
| `PIXABAY_API_KEY` | stock imagery | Optional | HAVE | |

**Launch-gate blockers:** none. Bot 2 is the only fully populated bot.
**GHA secrets:** all `BOT2_*` variants are referenced in `bot2-nightly.yml` — verify each is also set in repo secrets.

---

### Bot 1 — intent-hijacker

| Env var | Purpose | Req/Opt | Status | Notes |
|---|---|---|---|---|
| `DATABASE_URL` | Postgres | Required | HAVE (len=133) | |
| `SUPABASE_URL` / `_ANON_KEY` / `_SERVICE_ROLE_KEY` | DB | Required | HAVE | |
| `GROQ_API_KEY` | LLM router primary | Required | HAVE (len=56) | 1 key — not 230 |
| `GEMINI_API_KEY` | LLM router fallback | Required | HAVE (len=53) | 1 key |
| `NVIDIA_API_KEY` | LLM router | Required | HAVE (len=70) | 1 key |
| `OPENROUTER_API_KEY` | LLM router | Required | HAVE (len=73) | 1 key |
| `LLM_PROVIDER_ORDER` | router config | Required | HAVE | |
| `GROQ_MODEL_DRAFT` / `_SCORE` + Gemini/NVIDIA/OpenRouter equivalents | model pins | Required | HAVE | |
| `HUNTER_API_KEY` | email enrichment | Required | HAVE (len=40) | |
| `REDDIT_CLIENT_ID` / `_CLIENT_SECRET` / `_USERNAME` / `_PASSWORD` / `_USER_AGENT` | signal intake | Required | HAVE | |
| `NITTER_INSTANCES` | Twitter scrape | Required | HAVE | |
| `TELEGRAM_BOT_TOKEN` / `_CHAT_ID` | alerts | Required | HAVE | |
| `BOT1_DRY_RUN` / `_MAX_SIGNALS_PER_SOURCE` / `_MIN_INTENT_SCORE` | behaviour | Required | HAVE | |

**Launch-gate blockers:** none locally. **Watch-out:** `shared/llm/key_pool.py` supports `GROQ_API_KEY_1…N` rotation but only 1 key per provider is currently populated — the "230-key scramble" from Day 14 handoff has NOT landed in this `.env`.

---

### Bot 14 — gta-maps  (prompt priority #3)

No local `.env`. Required env from `.env.example`:

| Env var | Purpose | Req/Opt | Status | Notes |
|---|---|---|---|---|
| `DATABASE_URL`, `SUPABASE_*` | DB | Required | MISSING locally | set in GHA? see below |
| `GROQ_API_KEY`, `OPENROUTER_API_KEY` | LLM | Required | MISSING locally | |
| `BOT14_FLUX_API_KEY` | AI image gen | Required | MISSING | **launch gate** |
| `BOT14_TWITCH_CLIENT_ID` / `_CLIENT_SECRET` | stream data | Required | MISSING | **launch gate** — https://dev.twitch.tv/console/apps |
| `BOT14_YT_API_KEY` | YouTube stats | Required | MISSING | https://console.cloud.google.com/apis/credentials |
| `BOT14_RSC_EMAIL` / `BOT14_RSC_SESSION` | Rockstar Social Club | Required | MISSING | **launch gate** — manual login capture |
| `BOT14_GUMROAD_TOKEN` | map sales | Required | MISSING | https://gumroad.com/settings/advanced |
| `BOT14_RESEND_API_KEY` | pitch email | Required | MISSING | https://resend.com/api-keys |
| `BOT14_PITCH_FROM` | email from-address | Required | MISSING | |
| `BOT14_DRIVABLE_MASK_PATH` | asset path | Required | config only | |
| `TELEGRAM_BOT_TOKEN` / `_CHAT_ID` | alerts | Required | MISSING locally | |
| `BOT14_PITCH_LIVE`, `BOT14_UPLOAD_LIVE`, `BOT14_DRY_RUN` | gates | Required | — | |

**GHA secrets present** (from `bot14-*.yml`): `BOT14_FLUX_API_KEY`, `_GUMROAD_TOKEN`, `_RESEND_API_KEY`, `_RSC_SESSION`, `_TWITCH_CLIENT_ID/SECRET`, `_YT_API_KEY`, `_PITCH_FROM`, `_TELEGRAM_CHAT_ID`. I cannot see values, only names — confirm each has a value set.
**Launch-gate blockers:** FLUX, Twitch, YT, RSC session, Gumroad, Resend — **6 external signups** needed if not acquired yet.

---

### Bot 4 — dropship

Local `.env` has most bot-specific keys **but shared infra is placeholder**.

| Env var | Purpose | Req/Opt | Status | Notes |
|---|---|---|---|---|
| `DATABASE_URL` / `SUPABASE_*` | DB | Required | **PLACEHOLDER** | blocker |
| `GROQ_API_KEY`, `HUGGINGFACE_API_KEY`, `FIRECRAWL_API_KEY` | shared LLM/scrape | Required | **PLACEHOLDER** | blocker |
| `TELEGRAM_BOT_TOKEN` / `_CHAT_ID` | alerts | Required | **PLACEHOLDER** | |
| `BOT4_SHOPIFY_ADMIN_TOKEN` / `_STORE_DOMAIN` | storefront | Required | HAVE | |
| `BOT4_STRIPE_SECRET_KEY` / `_WEBHOOK_SECRET` | payments | Required | HAVE | |
| `BOT4_CJ_API_KEY` / `_CJ_WAREHOUSE_IDS` | CJ dropshipping | Required | HAVE | |
| `BOT4_PRINTIFY_API_KEY` / `_PRINTIFY_SHOP_ID` | POD | Required | HAVE | |
| `BOT4_ZENDROP_API_KEY` | Zendrop | Required | HAVE | |
| `BOT7_REDDIT_CLIENT_ID` / `_SECRET` | cross-import | Required | PLACEHOLDER | from Bot 7 |
| `BOT11_META_APP_TOKEN` / `_VERCEL_TOKEN` | cross-import | Required | PLACEHOLDER | likely stale ref — folder bot11 exists but note that .env.example was renamed; review whether bot4 still needs these |

**Launch-gate blockers:** shared infra copy-over from bot1 to bot4 `.env` would unblock in minutes.

---

### Bot 5 — faceless-video

Same pattern as Bot 4: bot-specific keys set, shared infra blank.

| Env var | Purpose | Req/Opt | Status | Notes |
|---|---|---|---|---|
| `DATABASE_URL` / `SUPABASE_*` / `TELEGRAM_*` | DB/alerts | Required | PLACEHOLDER | blocker |
| `GROQ_API_KEY`, `HUGGINGFACE_API_KEY`, `FIRECRAWL_API_KEY`, `PIXABAY_API_KEY` | shared | Required | PLACEHOLDER | blocker |
| `BOT5_GEMINI_API_KEY` | per-bot LLM | Required | HAVE (len=18) | **SUSPICIOUSLY SHORT** — real Gemini keys are len=39+; re-check |
| `BOT5_OPENROUTER_API_KEY` | per-bot LLM | Required | HAVE (len=18) | **SUSPICIOUSLY SHORT** — real OpenRouter keys len=73 |
| `BOT5_SESSION_ENC_KEY` | session crypto | Required | HAVE (len=19) | |
| `BOT5_NICHES` | content config | Required | PLACEHOLDER | blocker |
| `BOT5_POSTING_LIVE`, `BOT5_DRY_RUN`, and counters | gates | Required | HAVE | |

**Launch-gate blockers:** shared infra; `BOT5_NICHES`; verify short LLM keys aren't test stubs.

---

### Bot 6 — clipping

Mostly green, selectively blocked.

| Env var | Purpose | Req/Opt | Status | Notes |
|---|---|---|---|---|
| `DATABASE_URL` / `SUPABASE_*` / `TELEGRAM_*` / `GROQ_API_KEY` / `FIRECRAWL_API_KEY` | shared | Required | HAVE | |
| `HUGGINGFACE_API_KEY` | image | Optional | MISSING | may not be needed |
| `BOT6_GEMINI_API_KEY` / `BOT6_OPENROUTER_API_KEY` | per-bot LLM | Required | **MISSING** | blocker |
| `BOT6_YOUTUBE_API_KEY` | stream data | Required | HAVE | |
| `BOT6_TWITCH_CLIENT_ID` | stream data | Required | HAVE (len=58 — also looks long for a Twitch client_id; verify) | |
| `BOT6_TWITCH_CLIENT_SECRET` | stream data | Required | **MISSING** | blocker |
| `BOT6_REDDIT_SCRIPT_CLIENT_ID` | source | Required | HAVE | |
| `BOT6_REDDIT_SCRIPT_SECRET` | source | Required | **MISSING** | blocker |
| `BOT6_WHOP_API_KEY` | payout | Required | **MISSING** | **launch gate** — https://dash.whop.com/settings/developer |
| `BOT6_WHOP_PROGRAM_IDS` | payout | Required | HAVE | |
| `BOT6_SESSION_ENC_KEY` | crypto | Required | HAVE | |
| `BOT6_CHALLENGE_GMAIL_USER` / `_APP_PASSWORD` | 2FA solving | Required | MISSING | needed when posting-live |
| `BOT6_POSTING_LIVE`, `BOT6_DRY_RUN`, counters, `BOT6_SOURCE_COUNTRIES` | gates/config | Required | HAVE | |

**Launch-gate blockers:** Twitch client-secret, Whop API, Reddit secret, Gemini/OpenRouter per-bot, Gmail challenge creds.

---

### Bot 8 — affiliate

Status: shared green, bot-8-specific **all missing**; `.env` instead carries a block of `BOT14_*` keys (likely copy-paste pollution from the Bot 14 → Bot 11 renumber).

| Env var | Purpose | Req/Opt | Status | Notes |
|---|---|---|---|---|
| `DATABASE_URL`, `SUPABASE_*`, `TELEGRAM_*`, `GROQ_API_KEY`, `FIRECRAWL_API_KEY` | shared | Required | HAVE | |
| `PIXABAY_API_KEY`, `HUGGINGFACE_API_KEY` | | Optional | MISSING | |
| `BOT8_GEMINI_API_KEY` | per-bot LLM | Required | **MISSING** | blocker |
| `BOT8_OPENROUTER_API_KEY` | per-bot LLM | Required | **MISSING** | blocker |
| `BOT8_REDDIT_SCRIPT_CLIENT_ID` / `_SECRET` | source | Required | **MISSING** | blocker |
| `BOT8_YOUTUBE_API_KEY` | source | Required | **MISSING** | |
| `BOT8_STRIPE_CONNECT_SECRET_KEY` / `_WEBHOOK_SECRET` | 20% payout rail | Required | **MISSING** | **launch gate** — Stripe Connect platform acct |
| `BOT8_OMINVO_API_BASE_URL` / `_OMINVO_API_KEY` | affiliate backend | Required | **MISSING** | blocker |
| `BOT8_AFFILIATE_DASHBOARD_URL` | public link | Required | **MISSING** | |
| `BOT8_WEBHOOK_BASE_URL` | Stripe callbacks | Required | **MISSING** | |
| `BOT8_TELEGRAM_CHAT_ID` | per-bot alerts | Required | **MISSING** | |
| caps / gates (`_DAILY_DM_CAP`, `_OUTREACH_LIVE`, `_PAYOUT_LIVE`, `_DRY_RUN`, etc.) | | Required | — | |
| **Bleed-through:** `BOT14_*` keys in Bot 8's `.env` | | — | DELETE | these should not be there; see §Risks |

**Launch-gate blockers:** entire `BOT8_*` key set is missing. Bot 8 is one of the furthest from unblock despite its shared infra being populated.

---

### Bot 9 — newsletter + backlinks

No local `.env` at all. Required (from `.env.example`):

| Env var | Purpose | Status |
|---|---|---|
| `BOT9_BEEHIIV_API_KEY` / `_PUB_ID` | newsletter host | MISSING — **launch gate** |
| `BOT9_MEDIUM_TOKEN` | Medium xpost | MISSING |
| `BOT9_DEVTO_API_KEY` | DEV.to | MISSING |
| `BOT9_HASHNODE_API_KEY` | Hashnode | MISSING |
| `BOT9_MIRROR_API_KEY` | Mirror.xyz | MISSING |
| `BOT9_NOTION_TOKEN` / `_NOTION_DB_ID` | source of truth | MISSING |
| `BOT9_SUBSTACK_SESSION_COOKIES`, `BOT9_LINKEDIN_SESSION_COOKIES`, `BOT9_WORDPRESS_OAUTH`, `BOT9_BLOGGER_OAUTH`, `BOT9_TUMBLR_OAUTH` | session-auth platforms | MISSING |
| `BOT9_CANONICAL_BASE` | SEO | MISSING |
| `BOT9_TELEGRAM_CHAT_ID` | alerts | MISSING |
| `BOT_ID`, `BOT9_PUBLISH_LIVE`, `BOT9_DRY_RUN`, `BOT9_PLATFORM_STAGGER_MIN`, `BOT9_TOPIC_DEDUP_DAYS` | config | MISSING |

**No shared infra in .env.example** — unusual; likely inherited via `shared/config.py` at runtime from env or GHA.
**Launch-gate blockers:** everything. Signup URLs: beehiiv.com/settings, medium.com/me/settings, dev.to/settings/extensions, hashnode.com/settings/developer, mirror.xyz, notion.so/my-integrations.

---

### Bot 13 — stock-photo

No local `.env`. From `.env.example`:

| Env var | Purpose | Status |
|---|---|---|
| `DATABASE_URL`, `TELEGRAM_BOT_TOKEN`, `HUGGINGFACE_API_KEY`, `FIRECRAWL_API_KEY` | shared | MISSING |
| `BOT13_FLUX_MODEL` | AI art model | MISSING |
| `BOT13_SHUTTERSTOCK_API_KEY` / `_CONTRIBUTOR_ID` | marketplace 1 | MISSING — **launch gate** (Shutterstock contributor API) |
| `BOT13_ADOBE_STOCK_API_KEY` / `_CONTRIBUTOR_ID` | marketplace 2 | MISSING — **launch gate** |
| `BOT13_FREEPIK_API_KEY` | marketplace 3 | MISSING |
| `BOT13_POND5_FTP_HOST` / `_USER` / `_PASS` | marketplace 4 | MISSING — FTP creds (ask Pond5 contributor support) |
| `BOT13_IG_COOKIES_JSON` / `_PINTEREST_COOKIES_JSON` / `_BEHANCE_COOKIES_JSON` | social fanout | MISSING |
| caps + gates | | MISSING |

**No Bot 13 GHA workflows reference these yet** — confirm before `BOT13_UPLOAD_LIVE=true`.

---

### Bot 16 — music-sfx

No local `.env`. From `.env.example`:

| Env var | Purpose | Status |
|---|---|---|
| shared infra block | | MISSING locally |
| `BOT16_SUNO_API_KEY` | AI music gen | MISSING — **launch gate** (suno.ai paid tier) |
| `BOT16_STABLE_AUDIO_API_KEY` | AI music gen | MISSING |
| `BOT16_AUDIOJUNGLE_SESSION`, `BOT16_BANDCAMP_SESSION` / `_BAND_ID` | marketplaces | MISSING — session capture |
| `BOT16_POND5_FTP_HOST` / `_USER` / `_PASS` | marketplace | MISSING |
| `BOT16_GUMROAD_TOKEN` | direct sales | MISSING |
| `BOT16_DAILY_TRACK_LIMIT`, `BOT16_SUNO_PER_DAY`, `BOT16_STABLE_AUDIO_PER_DAY`, `BOT16_UPLOAD_LIVE`, `BOT16_DRY_RUN` | caps/gates | MISSING |

**GHA secrets referenced:** all `BOT16_*` names appear in `bot16-nightly.yml` / `_dispatch.yml` / `_royalty-poll.yml` — set them in repo secrets before scheduling live.

---

### Bot 17 — drop-service

Local `.env` **entirely literal `TODO_*` placeholders** — nothing real:

| Env var | Purpose | Status |
|---|---|---|
| `DATABASE_URL`, `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | shared | PLACEHOLDER: `TODO_*` |
| `GROQ_API_KEY`, `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `RESEND_API_KEY` | LLM + email | PLACEHOLDER: `TODO_*` |
| `BOT17_APOLLO_API_KEY` | lead sourcing | PLACEHOLDER — **launch gate** — https://app.apollo.io/#/settings/integrations/api |
| `BOT17_FIRECRAWL_API_KEY` | scrape | PLACEHOLDER |
| `BOT17_YOUTUBE_API_KEY` | source | PLACEHOLDER |
| `BOT17_LINKEDIN_SESSION_REF` | outreach | PLACEHOLDER |
| `BOT17_UPWORK_SESSION_COOKIES` | outreach | PLACEHOLDER — **launch gate** |
| `BOT17_WISE_API_KEY` | payouts | PLACEHOLDER — wise.com/user/account/api-tokens |
| `BOT17_PAYONEER_API_KEY` | payouts | PLACEHOLDER |
| `BOT17_GDRIVE_SERVICE_ACCOUNT_JSON` / `_GDRIVE_PARENT_FOLDER_ID` | deliverables | PLACEHOLDER |
| `BOT17_STRIPE_PRICE_IDS_JSON` / `_STRIPE_WEBHOOK_SECRET` | payments | PLACEHOLDER |
| `BOT17_AGENCY_NAME`, `BOT17_SUBDOMAIN` | branding | HAVE (real text) |
| caps + gates | | HAVE |

**Launch-gate blockers:** everything externally-sourced. This is the **furthest-from-unblock** bot.
**GHA secrets referenced:** 13 unique `BOT17_*` names in `bot17-*.yml`.

---

### Bot 3 — digital-products

| Env var | Purpose | Status |
|---|---|---|
| shared infra (`DATABASE_URL`, `SUPABASE_*`, `TELEGRAM_*`, `GROQ`, `HUGGINGFACE`, `FIRECRAWL`) | | PLACEHOLDER — blocker |
| `BOT7_REDDIT_CLIENT_ID` / `_SECRET` | source | PLACEHOLDER |
| `BOT3_GUMROAD_API_KEY` | marketplace | HAVE (len=14) — short; verify real |
| `BOT3_WHOP_API_KEY` | marketplace | HAVE (len=14) — short |
| `BOT3_LEMONSQUEEZY_API_KEY` / `_STORE_ID` | marketplace | HAVE |
| `BOT3_F5BOT_IMAP_HOST` | F5bot alerts | HAVE |
| `BOT3_F5BOT_IMAP_USER` / `_PASS` | | **MISSING** — blocker |
| `BOT3_SESSION_ENC_KEY` | crypto | HAVE |
| gates | | HAVE |

---

### Bot 7 — maps-scraper

| Env var | Purpose | Status |
|---|---|---|
| shared infra + `HUNTER_API_KEY` + `TELEGRAM_*` | | PLACEHOLDER — blocker |
| `BOT7_GUMROAD_ACCESS_TOKEN` | sales | **MISSING** |
| `BOT7_PAYHIP_API_KEY` | sales | **MISSING** |
| `BOT7_WHOP_API_KEY` | sales | **MISSING** |
| `BOT7_CHANNELS_ENABLED` | channel toggle | **MISSING** |
| `BOT7_DRY_RUN` + caps | gates | HAVE |

---

### Bot 10 — etsy-pod, Bot 11 — fiverr, Bot 12 — tiktok-shop, Bot 15 — twitch-analytics

Prompt said "excluded" — these folders do exist. Treating as present:

- **bot10-etsy-pod**: no `.env` at all. Needs Etsy OAuth (client/secret/access/refresh/shop_id), Pinterest access token + board map, Printify, FB page, IG, TikTok, Twitter bearer. All MISSING locally; all referenced in `bot10-*.yml` as GHA secrets.
- **bot11-fiverr**: `.env` is a stale copy of the Bot 14 scope — every key is prefixed `BOT14_*` in the `.env` but `.env.example` wants `BOT11_*`. This is a **real bug**: at runtime, `BOT11_*` lookups will miss. Fix: rename keys in `bot11-fiverr/.env`.
- **bot12-tiktok-shop**: same stale `BOT14_*` block as bot11 — same bug. Also missing `BOT12_TTS_AFFILIATE_TOKEN` / `_SHOP_ID`, `BOT12_FB_PAGE_TOKENS_JSON`, `BOT12_YT_CHANNEL_TOKENS_JSON`, `BOT12_OPENROUTER_API_KEY`.
- **bot15-twitch-analytics**: no `.env`. Needs Twitch client id/secret, Stripe secret + price id, Resend, pitch-from. All MISSING.

### Bot 18 / Bot 19 / Bot 20 / Bot 21

**No folders on disk.** Prompt likely stale vs. memory's renumber note. If these are the intended names for in-flight work, no audit possible until folders exist.

---

## Shared infra — `shared/llm/` rotation

Router: `shared/llm/router.py` → traverses `LLM_PROVIDER_ORDER` (default `groq,gemini,nvidia,openrouter`).
Key pool: `shared/llm/key_pool.py` supports **N keys per provider** via `GROQ_API_KEY`, `GROQ_API_KEY_1`, `GROQ_API_KEY_2` … (same for `GEMINI_`, `NVIDIA_`, `OPENROUTER_`, `GROK_`).

| Provider | Base env name | Keys counted in bot1 `.env` | Keys counted in bot2 `.env` |
|---|---|---|---|
| groq | `GROQ_API_KEY` | 1 | 1 |
| gemini | `GEMINI_API_KEY` | 1 | 1 |
| nvidia | `NVIDIA_API_KEY` | 1 | 1 |
| openrouter | `OPENROUTER_API_KEY` | 1 | 1 |
| grok (xAI) | `GROK_API_KEY` | 0 — **in router but no key present anywhere** | 0 |

**Code references other providers NOT in the router**: none of `anthropic`, `openai`, `deepseek`, `together`, `huggingface` are wired into `shared/llm/providers/`. The `HUGGINGFACE_API_KEY` env in many bots is used directly by scripts, not the router.

---

## Dec 4 API scramble status (per Day 14 handoff §9)

- **Phase 1 — social-media APIs:** HAVE in Bot 2 (`BOT2_*` set of Reddit/X/Meta/LinkedIn/TikTok/Pinterest/Bluesky/YouTube etc.). Bot 6 has partial Reddit/YouTube/Twitch — Twitch secret MISSING. Bots 10/11/12/13/14/15/16/17 either no `.env` or placeholders.
- **Phase 2 — "230 LLM keys":** **NOT PRESENT.** Only one key per provider is populated in any `.env` reviewed. `key_pool.py` is capable of many; the keys aren't there. If the scramble was pushed to GHA secrets only, those are opaque to this read — but the local `.env` does not reflect it.
- **Phase 3 — GHA secrets:** 156 unique names referenced across workflows (full list above). Values opaque from here.
- **Phase 4 — `shared/llm/` rotation working?** Not smoke-tested (prompt said read-only). Code path exists and is wired; with a single key per provider, rotation degrades to fallback-only (no in-provider rotation).
- **Phase 5 — anything else:** no separate phase 5 artifact found in repo.

---

## Top 5 bots closest to unblock (fewest missing externals)

1. **Bot 2** — 0 blockers. Live.
2. **Bot 1** — 0 blockers locally; want more LLM keys for rotation.
3. **Bot 4** — only shared infra missing in `.env`; bot-specific keys all present. Minutes away.
4. **Bot 3** — short/suspect keys + F5bot IMAP user/pass. One Gmail cred away.
5. **Bot 6** — needs Twitch secret, Whop, Reddit secret, per-bot Gemini/OpenRouter (5 keys).

## Top 3 bots furthest from unblock

1. **Bot 17** — every external is `TODO_*`. Apollo, Upwork, Wise, Payoneer, GDrive, Stripe, Firecrawl, YouTube, LinkedIn, Resend. ~10 signups.
2. **Bot 9** — no `.env`. Needs 6+ platform tokens (Beehiiv, Medium, DEV.to, Hashnode, Notion, Mirror) plus cookies for Substack/LinkedIn/WordPress/Blogger/Tumblr.
3. **Bot 13** — no `.env`. Needs 4 stock-art marketplace API keys (Shutterstock contributor, Adobe Stock, Freepik, Pond5 FTP) + Flux config + 3 social cookies.

Honorable mentions: Bot 10 and Bot 16 are also effectively empty-local, each needing 6–8 externals.

---

## Risks surfaced during the audit (not fixes)

- **`bot11-fiverr/.env` and `bot12-tiktok-shop/.env` contain `BOT14_*`-prefixed keys** instead of `BOT11_*` / `BOT12_*`. Code reads `BOT11_*` / `BOT12_*`. These bots cannot read their own creds at runtime. This looks like a side-effect of the renumber referenced in user memory (bot14→bot11/bot12 is not among the memory's mappings, suggesting the keys were hand-copied). Not fixed per read-only rule.
- **`bot8-affiliate/.env` carries a `BOT14_*` block** that doesn't belong to Bot 8 — likely the same copy-paste bleed-through.
- **Bot 17 `.env` ships with literal `TODO_*` strings** for every secret. Per the Bot 13 `dab97e4` placeholder-must-not-ship rule, this would fail a placeholder-check on commit if that rule is enforced repo-wide.
- **Several bot .envs show API-key values far shorter than typical for the provider** (e.g. BOT3/5/17 key lens 13–18). Could be dev stubs; verify before go-live.
- **`shared/llm/key_pool.py` advertises N-key rotation** but the "230 keys" scramble isn't in any local `.env`. If it lives only in GHA, local workers (`workers/`) won't see it.
