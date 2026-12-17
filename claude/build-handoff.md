# Ominvo Fleet — Build Handoff

**Updated:** 2026-12-17 (day20)
**Audience:** future-self and any new agent picking this repo up cold. This file is the single-page map of the whole fleet; the Day 19 audit at `claude/audit-day19.md` is the point-in-time deep dive.

## 1. Project overview

Ominvo is a 17-bot fleet (SaaS + content). The umbrella brand (ominvo.com) is a reviews + discovery product; the 17 bots feed it, protect it, and run adjacent passive-revenue experiments. Each bot runs on GitHub Actions cron, writes to a shared Supabase, posts approval cards to a single shared Telegram, and routes outbound through either `shared/social/` (API adapters) or `bot2-social-factory/src/playwright_adapters/` (browser adapters).

The fleet runs under one voice (the "Ominvo umbrella values") but each bot has its own product + voice-pack. The umbrella values are:

- **We-not-I.** Ominvo is a team speaking. First-person "I" in brand-facing copy is rejected by `bot2-social-factory/src/anti_pillar.py`. Exceptions: the Bot 11 Fiverr persona (solo-freelancer by design) and the Bot 14 creator-DM voice (first-person modder).
- **US English only.** `-ise` / `-our` / `colour` / `favourite` rejected by validator.
- **Transparent about AI.** Marketplace listings carry the platform's AI-content flag where offered. Social captions carry `#aiart` / `#aimusic` / `#aiaudio` tags.
- **No banned claims.** Never claim Trustpilot / Yelp / Meta / Instagram-reviews support (coming soon). Never claim platform partnership. Never claim guaranteed outcomes.
- **No hype openings, no fake vulnerability, no AI listicle phrasing, no 3+ emoji stuffing.** See `bot2-social-factory/src/anti_pillar.py` for the live rules.

## 2. Renumber record (2026-12-05)

The fleet was renumbered on 2026-12-05 when four pre-planned bots were dropped (Programmatic SEO, Free Tools, AI API Reseller, Micro-SaaS Factory). Slot IDs were reused with different products. This table is the Rosetta stone for any pre-renumber doc or commit message:

| New ID | Old ID | Current product |
|---|---|---|
| bot10 | bot13 | Etsy POD |
| bot11 | bot14 | Fiverr auto-service |
| bot12 | — (new slot after drop) | TikTok Shop affiliate |
| bot13 | bot17 | Stock photo / AI art |
| bot14 | bot18 | GTA 5 race maps + pitcher |
| bot15 | bot19 | Twitch analytics SaaS |
| bot16 | bot20 | AI music + SFX packs |
| bot17 | — (new slot) | Drop servicing |

**What this means for the code:** folder names, env prefixes (`BOT14_UPLOAD_LIVE`), SQL table prefixes (`bot14_maps`), and GHA workflow filenames (`.github/workflows/bot14-nightly.yml`) all use the **new** IDs. README H1 headers in bot13/14/15/16 still say the old numbers ("Bot 17" / "Bot 18" etc.) — these are cosmetic and each voice-pack flags the discrepancy.

**Rule for the future:** never reuse a dropped slot ID without updating this table.

## 3. Per-bot roster

Legend for status: **ALIGNED** = scope locked, tests present, workflow live / **PARTIAL** = scope locked but tests thin or coverage gaps / **DRIFTED** = code disagrees with spec / **STUBBED** = scaffold only.

| Bot | Name | Scope one-liner | Status (post day20) | Key files | Workflows | Voice-pack |
|---|---|---|---|---|---|---|
| 1 | intent-hijacker | Scrape buying-intent signals, draft disclosed Ominvo reply, dispatch via contact form or social reply | ALIGNED | `src/dispatch/`, `workers/nightly_run.py`, `src/outreach/opt_out_filter.py` (new day20) | bot1-nightly.yml | voice spec lives in `src/voice/` per channel |
| 2 | social-factory | 14-platform content queue + dispatcher (Ominvo house voice) | PARTIAL | `src/anti_pillar.py`, `src/platform_router.py`, `src/content_generator.py`, `workers/nightly_run.py` | bot2-nightly.yml | `src/anti_pillar.py` + `README.md` (new day20) |
| 3 | digital-products | Digital product gen + launch | PARTIAL | `src/` | — | — |
| 4 | dropship | Dropshipping test bench | PARTIAL | `src/` | — | — |
| 5 | faceless-video | Faceless video render pipeline (reused by bot12) | PARTIAL | `src/` | — | — |
| 6 | clipping | 3 brands × 4 platforms, Whop + AdSense monetisation, 51 renders/day, 3 hook variants per clip | ALIGNED | `src/approval/hooks.py`, `src/bounty/whop.py`, `src/scheduler/rapid_response.py`, `sql/001_bot6_schema.sql` | bot6-nightly.yml | — (in-README) |
| 7 | maps-scraper | Google Maps local-biz feed (feeds bot1) | ALIGNED | `src/` | bot7-nightly.yml, bot7-relist.yml, bot7-telegram-webhook-tool.yml | — |
| 8 | affiliate | 20% recurring commission, Stripe Connect, 9-step cycle | ALIGNED | `src/outreach/opt_out_filter.py`, Stripe Connect wiring | bot8-nightly.yml, bot8-outreach.yml, bot8-commission-run.yml | — (in-README) |
| 9 | newsletter | Beehiiv / Blogger / Medium / Substack / Tumblr publishing + backlink poller (publishing-only, no per-recipient outbound) | PARTIAL | `src/publishers/`, `src/backlinks/poller.py`, `src/repurpose/dispatcher.py` | bot9-nightly.yml, bot9-dispatch.yml, bot9-backlinks.yml | — |
| 10 | etsy-pod | Etsy POD + Pinterest-primary, 10 pins/day single account, 60-day 0-sales loser gate, SimHash Hamming <8 (day20 fix) | PARTIAL → close to ALIGNED | `src/design/dedup.py`, `src/social/pinterest.py`, `src/orchestrator.py` | bot10-nightly.yml, bot10-order-poll.yml, bot10-social-fanout.yml | `docs/voice-pack.md` |
| 11 | fiverr | 10-gig auto-service, 5-platform fan-out, solo-freelancer voice (sole "I" exception) | PARTIAL | `src/` + 10 gig modules | bot11-nightly.yml, bot11-order-poll.yml | `docs/voice-pack.md` |
| 12 | tiktok-shop | TikTok Shop affiliate × 4 platforms (TikTok + IG Reels + YT Shorts + FB Reels), 5-axis Groq scoring, FTC #ad hard-gate | PARTIAL | `src/orchestrator.py`, `src/discover/`, `src/generate/`, `src/dispatch/` | bot12-discovery.yml, bot12-dispatch.yml, bot12-generation.yml, bot12-metrics.yml, bot12-commission.yml | — (in-README; header fix day20) |
| 13 | stock-photo | 50–200 Flux images/day → Adobe / Shutterstock / Freepik / Pond5, 4 angles × 2–3 palettes, 90-day dedup | PARTIAL | `src/render/flux.py`, `src/concepts/scorer.py` | — | `docs/voice-pack.md` (new day20) |
| 14 | gta-maps | Procedural GTA 5 race maps → RSC upload → creator DMs → monthly Gumroad pack, `BOT14_UPLOAD_LIVE` gated | ALIGNED | `scripts/bake_drivable_mask.py`, `src/generator/drivable_mask.py`, `src/config.py` | bot14-nightly.yml, bot14-pitch.yml, bot14-upload.yml, bot14-monthly-pack.yml | `docs/voice-pack.md` (new day20) |
| 15 | twitch-analytics | 10K+ follower Twitch streamer growth reports + $29/mo SaaS dashboard | STUBBED | `src/` | bot15-nightly.yml, bot15-pitch.yml, bot15-digest.yml, bot15-mrr-poll.yml | `docs/voice-pack.md` (new day20) |
| 16 | music-sfx | Suno + Stable Audio Open → AudioJungle / Pond5 / Bandcamp / Gumroad, melodic-contour dedup | STUBBED | `src/` | bot16-nightly.yml, bot16-dispatch.yml, bot16-royalty-poll.yml, bot16-digest.yml | `docs/voice-pack.md` (new day20) |
| 17 | drop-service | Drop servicing (Video Editing + AI UGC), 13-item operator gate, $22k MRR Feb target | PARTIAL | `src/` | bot17-discover.yml, bot17-intake-poller.yml, bot17-outreach.yml, bot17-qa-poller.yml, bot17-monthly-payout.yml, bot17-weekly-digest.yml | — |

**Bot 21** does not exist yet. It's a brief-only placeholder for a future outreach bot that would share the opt-out blocklist with bot1 + bot8.

## 4. Shared infra inventory

| Path | What it does | Status |
|---|---|---|
| `shared/llm/` | 11 provider adapters (cloudflare, cohere, gemini, grok, groq, huggingface, nvidia, openrouter, siliconflow, zai + `_openai_compat.py`), 4 workers (spec_fit, redundancy, pool_health, output_utility), `pool.py` + `router.py` + `key_pool.py`. Per-bot soft/hard caps via env. | ALIGNED |
| `shared/sql/004_llm_pool.sql` | Tables: `llm_usage`, `llm_override_decisions`. | ALIGNED |
| `scripts/llm_analyzer_nightly.py` + `.github/workflows/llm-analyzer.yml` | Nightly usage + override analysis. | ALIGNED |
| `shared/social/` | 7 provider adapters (linkedin, meta, pinterest, reddit, tiktok, x, youtube), 7 token-refresh rotators. | ALIGNED |
| `shared/sql/005_social_pool.sql` | Tables: `social_post_log`, `social_token_rotations`, `social_account_registry`. | ALIGNED |
| `scripts/social_token_health_nightly.py` + `.github/workflows/social-token-health.yml` | Nightly token-expiry audit. | ALIGNED |
| `shared/media/` | Pooled HuggingFace rotation → Cloudflare Workers AI fallback → Pollinations.ai fallback, used by bot10 flux_client + bot13 render/flux. | ALIGNED |
| `shared/approval_poll_core.py` + `.github/workflows/approval-poll.yml` | Single Telegram bot serving every bot. Bot-agnostic dispatch keyed on `{BOT_PREFIX}_TELEGRAM_CHAT_ID`. | ALIGNED |
| `shared/outreach_optout.py` + `shared/sql/003_outreach_cross_bot.sql` | `shared_outreach_optouts` + `shared_dm_sends` tables. Now consulted by bot1 (`src/outreach/opt_out_filter.py` — day20) and bot8 (`src/outreach/opt_out_filter.py`). Bot 9 intentionally out of scope (publishing only). Bot 21 will inherit the pattern. | PARTIAL → close to ALIGNED |
| `shared/resilience/rate_limiter.py` | Per-platform posting caps — note the Pinterest 50/day entry is stale and conflicts with per-bot 10/3/2 caps documented in voice-packs. **See open items.** | DRIFTED |
| `shared/playwright_base.py` | Shared Playwright context + screenshot-on-fail helper. | ALIGNED |

## 5. Day 19 audit items + day20 PR state

Day 19 identified 10 drift items ranked by impact. Day20 PR status:

| # | Item | Day20 state |
|---|---|---|
| 1 | `shared/pinterest_cadence_router.py` does not exist; `rate_limiter.py` allows 50/day | **OPEN** — not fixed in day20; voice-packs document per-bot caps that override; shared router still to be built |
| 2 | Cross-bot shared queue claim is aspirational (bots 6/9/13/14 don't write to `bot2_content_queue`) | **OPEN** — needs product decision (keep aspirational, or wire it) |
| 3 | Shared suppressions wiring is half-built | **FIXED** — bot1 wired in day20; bot8 already wired; audit note updated to "3 bots share (bot1 + bot8 + bot21 when built)"; bot9 intentionally out of scope |
| 4 | Bot 10 SimHash Hamming default = 4, not <8 | **FIXED** — day20 raised to 8 |
| 5 | Bot 13 SimHash window = 90d; bot10 = 60d — mismatched windows | **CLOSED (as intentional)** — voice-packs now document that 60d (POD) and 90d (stock) are deliberate, keyed to how fast each marketplace indexes |
| 6 | Bot 15 / Bot 16 have 0 tests | **OPEN** — scope locked in voice-packs, tests to follow |
| 7 | Bot 12 (tiktok-shop) slot reused with no handoff doc | **CLOSED** — bot12 README is the spec; day20 fixed the "Bot 16" header and voice is captured in-README |
| 8 | Bot 17 has no Pinterest wiring despite shared-cadence assumption | **OPEN** — bot17 may not need Pinterest; voice-pack to be written |
| 9 | Spec docs missing | **FIXED** — this file (`claude/build-handoff.md`) |
| 10 | Bot 2 has no README | **FIXED** — day20 added `bot2-social-factory/README.md` |

## 6. Governance — adding / renumbering a bot

**Adding a new bot:**

1. Pick the next unused slot ID (do not reuse a dropped ID — update section 2's table if you must).
2. Scaffold `botN-<name>/` with `src/`, `tests/`, `pyproject.toml`, `.env.example` (`BOTN_*` prefix), `README.md`, and `docs/voice-pack.md`.
3. Voice-pack MUST inherit umbrella values (section 1). If the bot needs a persona exception (like bot11's solo-freelancer or bot14's modder DM voice), state the exception at the top of the voice-pack with reasoning.
4. Add SQL migration under `shared/sql/00N_botN_*.sql`.
5. Add GHA workflows under `.github/workflows/botN-*.yml`.
6. Add entry to this file's section 3 roster.
7. If the bot does outbound outreach to third-party individuals, wire `shared.outreach_optout` with a `botN/src/outreach/opt_out_filter.py` mirroring the bot1/bot8 pattern.
8. If the bot posts to social platforms, prefer `shared/social/` adapters; fall back to bot2 playwright adapters only when the API is unavailable.

**Renumbering a bot:**

1. Add a new row to section 2's table.
2. Rename the folder (`git mv botOLD-* botNEW-*`).
3. Grep-and-replace env prefixes: `BOTOLD_` → `BOTNEW_`.
4. Rename SQL tables and GHA workflow filenames.
5. **Update README H1 and any voice-pack renumber notes.** (This step was partially skipped on 2026-12-05; day20 voice-packs flag the discrepancy.)
6. Grep for stale references in docs, memory, and scripts.

**Dropping a bot:**

1. Move its folder to an archive branch (don't delete from history).
2. Remove its GHA workflows.
3. Keep its SQL tables for 60 days before dropping (lets any residual data finish writing).
4. Add the drop to section 2.
5. Do not reuse the slot ID in the same quarter without flagging it here.

## 7. Where to look next

- `claude/audit-day19.md` — Dec 17 static audit (what was built vs what the briefs claimed).
- `shared/llm/MIGRATION.md` — LLM pool migration state and per-bot cap tables.
- Per-bot `README.md` — product-level scope and runbook.
- Per-bot `docs/voice-pack.md` where present — brand-voice contract.
- `bot2-social-factory/src/anti_pillar.py` — live regex gates for umbrella values.
