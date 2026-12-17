# Audit — Day 19 (2026-12-17)

**Mode:** READ-ONLY static audit. No files modified, nothing committed, no runtime checks.
**Scope note (IMPORTANT):** The audit brief references source-of-truth docs that do **not** exist on disk:
  - `claude/handoff.md` — MISSING
  - `claude/build-handoff.md` — MISSING
  - `claude/bot18-build-brief.md` — MISSING
  - `claude/bot21-build-brief.md` — MISSING

The only doc in `claude/` is `api-audit-day16.md`. In the absence of those specs, this audit was done against (a) per-bot `README.md` + `docs/voice-pack.md` (locked bot scope), (b) `shared/llm/MIGRATION.md`, (c) actual code, and (d) the user's auto-memory — which records a **bot renumber on 2026-12-05**: `bot13→10, bot14→11, bot16→12, bot17→13, bot18→14, bot19→15, bot20→16`.

**Consequence:** the brief's claim that bot10/11/12/15 are *dropped* uses the **old numbering**. Under current folder layout those slot IDs are **active** and reused. The audit below is against the **current** 17-bot fleet as it exists on disk.

Where "old spec" is referenced below, it's mapped forward using the renumber table.

---

## 1. Executive summary

| Bot | Verdict | Top blocker | Notes |
|-----|---------|-------------|-------|
| bot1 intent-hijacker | ALIGNED | — | 5,724 py lines, 282 tests; most mature bot |
| bot2 social-factory | PARTIAL | No `README.md`; 14-adapter target split across api/playwright | 12 adapters found (bluesky/fb/ig/linkedin/medium/nextdoor/pinterest/producthunt/quora/reddit/threads/tiktok/x/youtube — note dual linkedin, no separate meta vs fb/ig; `_api_stub.py` present) |
| bot3 digital-products | PARTIAL | Few tests (2), no shared-queue integration verified | README present |
| bot4 dropship | PARTIAL | 6 tests, mid-maturity | — |
| bot5 faceless-video | PARTIAL | 4 tests | — |
| bot6 clipping | ALIGNED | — | 3-hook variant wired (`src/approval/hooks.py`), Whop bounty tracker, aging gate present |
| bot7 maps-scraper | ALIGNED | — | Nightly + relist + telegram-webhook workflows |
| bot8 affiliate | ALIGNED | — | shared-outreach suppressions wired via `shared.outreach_optout` |
| bot9 newsletter | PARTIAL | No direct `bot2_content_queue` insert found — repurposes via own dispatcher | — |
| bot10 etsy-pod (ex bot13) | DRIFTED | SimHash **Hamming default = 4**, voice-pack says 60-day window, old spec referenced "Hamming <8" | `src/design/dedup.py:25` — `hamming: int = 4`. Pin cap 10/day documented in voice pack (matches old bot13 spec). 60-day loser gate confirmed in docs. |
| bot11 fiverr (ex bot14) | PARTIAL | Tests = 3, voice pack present | — |
| bot12 tiktok-shop | PARTIAL / ORPHAN-NUMBER | **New scope not listed in audit brief; old bot12 (AI API Reseller) was dropped per memory** — this folder reuses the slot with a different product | 35 py files, README present, 2 tests. Needs explicit handoff doc to validate scope. |
| bot13 stock-photo (ex bot17) | PARTIAL | 1 test only; SimHash dedup present (`src/concepts/scorer.py`) but window is 90-day not 60-day in that file | Daily-pipeline-style modules present |
| bot14 gta-maps (ex bot18) | ALIGNED | — | `data/`-style mask baker exists (`scripts/bake_drivable_mask.py` + `src/generator/drivable_mask.py`); `BOT14_UPLOAD_LIVE=false` default confirmed in `.env.example:37` and read in `src/config.py:20` (brief said env `BOT18_UPLOAD_LIVE` — that's the old name; current code uses renumbered `BOT14_` prefix correctly) |
| bot15 twitch-analytics (ex bot19) | STUBBED-ish | 0 tests | 33 py files, README present |
| bot16 music-sfx (ex bot20) | STUBBED-ish | 0 tests | 43 py files |
| bot17 drop-service | PARTIAL | No Pinterest usage found (brief said bot17 shares Pinterest cadence with bot13 for 10 pins/day TOTAL) | 6 workflows (discover, intake-poller, monthly-payout, outreach, qa-poller, weekly-digest); no pinterest calls found |

**bot21 expected brief-only, scaffold absent:** CONFIRMED — no `bot21*` folder on disk, no workflows.

---

## 2. Shared infra audit

### 2.1 `shared/llm/` pool (9 providers, caps, workers, analyzer)

- Providers in `shared/llm/providers/`: **11 files** — `cloudflare, cohere, gemini, grok, groq, huggingface, nvidia, openrouter, siliconflow, zai` + `_openai_compat.py` base. Brief says 9 — present fleet exceeds target. ✅ **No missing provider.**
- Workers in `shared/llm/workers/`: **4 modules present** — `spec_fit.py`, `redundancy.py`, `pool_health.py`, `output_utility.py`. ✅ Matches spec exactly.
- DB layer: `shared/llm/pool_db.py` exists. `llm_usage` + `llm_override_decisions` tables created in `shared/sql/004_llm_pool.sql`. ✅
- Router: `shared/llm/router.py` + `pool.py` + `key_pool.py` + `pool_state.py` present. Per-bot caps / 4-worker override gate: static-audit only — functions present, **runtime enforcement not verified** (would require running).
- Analyzer: `scripts/llm_analyzer_nightly.py` ✅ + `.github/workflows/llm-analyzer.yml` ✅

**Verdict:** ALIGNED.

### 2.2 `shared/social/` pool

- `shared/social/` **exists** (contrary to brief's "NOT YET BUILT" expectation).
- Providers found: `linkedin, meta, pinterest, reddit, tiktok, x, youtube` — 7 files. Brief expected `{tiktok,meta,pinterest,linkedin,youtube,x,reddit}`. ✅ All 7.
- `shared/social/token_refresh/` present (includes `pinterest_refresh.py` seen).
- SQL `shared/sql/005_social_pool.sql` creates `social_post_log`, `social_token_rotations`, `social_account_registry`. ✅ Matches spec table names.

**Verdict:** ALIGNED (more built than brief expected — brief is stale).

### 2.3 `shared/approval_poll_core.py`

- File exists. Header comment: "Shared Telegram poll loop with pluggable per-bot handlers … One Telegram bot now serves every bot."
- `.github/workflows/approval-poll.yml` exists (cron cadence not re-verified line-by-line here but file present). ✅
- Bot-agnostic design confirmed in docstring. Static audit — no hardcoded `BOT_ID`.
- `{BOT_PREFIX}_TELEGRAM_CHAT_ID` configuration: not individually grepped across every bot — spot checks on bot1/bot2/bot6/bot14 `.env.example` would be needed.

**Verdict:** ALIGNED (bot-prefix env coverage sampled only).

### 2.4 Bot 2 content queue (`bot2_content_queue`) + 14 adapters

- Table defined in `bot2-social-factory/supabase/migrations/20261120000000_bot2_schema.sql`. ✅
- Platform router + dispatcher read/write it (`src/platform_router.py`, `src/content_generator.py`, `workers/nightly_run.py`).
- **Adapters: split across `api_adapters/` (9 files) and `playwright_adapters/` (12 files).** Combined coverage (unique platforms): bluesky, facebook, instagram, linkedin, medium, nextdoor, pinterest, producthunt, quora, reddit, threads, tiktok, x, youtube → **14 platforms ✅** (facebook + instagram via playwright only).
- Cross-bot imports / queueing from bot6/9/13/14: grep found **no `from bot2` imports** in other bots; **no `bot2_content_queue` inserts** from bot9 (has its own `src/repurpose/dispatcher.py`).

**Verdict:** PARTIAL — adapters & table ✅, but **the cross-bot share hypothesis in the brief is not realized** — bots 6/9/13/14 do not actually queue into `bot2_content_queue`.

### 2.5 Shared Pinterest cadence router (10 pins/day TOTAL, bot13 + bot17 share)

- **`shared/pinterest_cadence_router.py` does NOT exist.** No file matches.
- Pinterest cadence rules live inside individual bots: `bot10-etsy-pod/src/social/pinterest.py` and voice-pack caps (10/day single account). `bot17-drop-service` has **no pinterest refs at all** — grep returned empty.
- Rate limit of `pinterest: posts_per_day=50` found in `shared/resilience/rate_limiter.py:26` — contradicts the "10/day TOTAL" rule the brief claims.

**Verdict:** NOT-BUILT (shared router) + DRIFT (per-bot caps don't line up with 10/day TOTAL shared cap; `shared/resilience/rate_limiter.py` allows 50/day).

### 2.6 Shared suppressions (bot1/8/21 — 3 bots, not 4)

- **No `suppressions` table found** in `shared/sql/*.sql`. The closest is `shared_outreach_optouts` in `003_outreach_cross_bot.sql` (also `shared_dm_sends`).
- `shared/outreach_optout.py` is the shared implementation.
- bot8 wraps it (`bot8-affiliate/src/outreach/opt_out_filter.py`). **bot1 now wraps it too** (`bot1-intent-hijacker/src/outreach/opt_out_filter.py`, added day20) and `workers/nightly_run.py` consults it before both contact-form and social-reply dispatch. bot21 does not exist yet.
- **bot9 intentionally out of scope:** publishing-only (beehiiv/blogger/medium/substack/tumblr) — no per-recipient outbound surface to gate. If bot9 ever adds webmaster/backlink outreach, that becomes a 1-import + 1-check addition at the new function, not a cross-bot refactor.

**Verdict (post day20):** PARTIAL → close to ALIGNED. 3 bots share (bot1 + bot8 + bot21 when built); bot9 is publishing-only. "One stop kills all" promise is now deliverable across the two live outreach bots (bot1, bot8); bot21 will inherit the pattern.

---

## 3. Per-bot deep dive

### Bot 1 — intent-hijacker
**Planned scope:** Inbound-intent capture + outbound DM/email.
**Built:** 5,724 py lines, 282 tests, README ✅, `.env.example` ✅.
**Alignment:** Most mature bot. Nightly workflow present.
**Drift:** None observed in sample.
**Verdict:** ALIGNED.

### Bot 2 — social-factory
**Planned scope:** 14-platform content queue + dispatcher.
**Built:** No root README; `sql/schema.sql` + `supabase/migrations/...` ✅; `src/anti_pillar.py` ✅ (has We-not-I gate, US-English gate, banned-claims — spec rules 1–7 visibly implemented in docstring and code).
**Workflow:** `.github/workflows/bot2-nightly.yml` ✅.
**Drift:** 14-platform spec met across two adapter dirs (api + playwright). Other bots don't actually enqueue into `bot2_content_queue` — the shared-queue claim is aspirational.
**Missing:** README (bot2 is the only bot without one).
**Verdict:** PARTIAL.

### Bot 3 — digital-products
**Built:** 30 py, 2 tests, README ✅. No bot3 GHA workflow spotted in listing.
**Verdict:** PARTIAL.

### Bot 4 — dropship
**Built:** 43 py, 6 tests, README ✅. No bot4 workflow spotted.
**Verdict:** PARTIAL.

### Bot 5 — faceless-video
**Built:** 46 py, 4 tests, README ✅. No bot5 workflow spotted.
**Verdict:** PARTIAL.

### Bot 6 — clipping
**Planned scope:** Clipping × 3 brands × 4 platforms, Whop + AdSense monetisation, 51 renders/day.
**Built:** 55 py, 2 tests; README names "Whop bounties"; `src/approval/hooks.py` generates exactly 3 hook variants per clip (spec rule ✅); `src/scheduler/rapid_response.py` has aging-window logic; `src/bounty/whop.py` exists; `sql/001_bot6_schema.sql` creates bounty tables.
**Alignment:** 3-hook variant ✅, Whop enrollment table ✅. `AGING_DAYS_MIN=10` env not verified, but aging gate function exists.
**Verdict:** ALIGNED.

### Bot 7 — maps-scraper
**Built:** 34 py, 3 tests, README ✅. 3 workflows (nightly, relist, telegram-webhook-tool). Suggests mature.
**Verdict:** ALIGNED.

### Bot 8 — affiliate
**Planned scope:** Affiliate engine 20% recurring, Stripe Connect, 9-step cycle.
**Built:** 43 py, 2 tests, README ✅. `outreach/opt_out_filter.py` wraps `shared.outreach_optout`. 3 workflows (nightly, outreach, commission-run).
**Verdict:** ALIGNED.

### Bot 9 — newsletter
**Planned scope:** Newsletter + backlink farm, 13-step build.
**Built:** 36 py, 3 tests, README ✅. 3 workflows (nightly, dispatch, backlinks). Own repurpose dispatcher — does **not** route through bot2_content_queue.
**Drift:** Cross-bot share with bot2 not realized.
**Verdict:** PARTIAL.

### Bot 10 — etsy-pod *(was bot13)*
**Planned scope (per voice-pack):** Etsy POD + Pinterest-primary; 3 pins/listing baseline, 4 if winner; 10 pins/day single account; 60-day 0-sales loser gate.
**Built:** 34 py, **0 tests**, README ✅, voice-pack ✅, 3 workflows (nightly, order-poll, social-fanout).
**Alignment:**
- SimHash dedup present (`src/design/dedup.py`); **default Hamming threshold = 4**, not <8 as paste's "old bot13" line claims. The voice-pack doesn't reproduce a Hamming number so the code is the authority — but **note the drift against the brief's claim**.
- 10 pins/day cap: documented in voice-pack. Code-side router absent (see shared Pinterest cadence drift).
- 60-day loser gate: documented in voice-pack line 146. Code enforcement not verified in this pass.
- "Winner replaces viral tier not stacking": not directly inspected.
**Missing:** Tests.
**Verdict:** DRIFTED.

### Bot 11 — fiverr *(was bot14)*
**Planned scope:** Fiverr 10-gig auto-service, 5-platform fan-out.
**Built:** 48 py, 3 tests, README ✅, voice-pack ✅. 2 workflows (nightly, order-poll).
**Verdict:** PARTIAL.

### Bot 12 — tiktok-shop
**Planned scope:** **UNKNOWN** — audit brief lists bot12 as dropped (AI API Reseller) but this is a reused slot number. No handoff doc explains the new scope.
**Built:** 35 py, 2 tests, README ✅, 5 workflows (discovery, dispatch, generation, metrics, commission).
**Verdict:** ORPHAN-NUMBERED — *cannot verify scope; audit this manually*.

### Bot 13 — stock-photo *(was bot17)*
**Planned scope (memory 2026-12-02):** Stock photo / Flux AI art, 4 marketplaces, 10-step daily pipeline.
**Built:** 30 py, **1 test**, README ✅. `src/concepts/scorer.py` uses SimHash from `shared.resilience.content_varier` with **90-day** window (file says "within last 90 days") — this may collide with the 60-day convention elsewhere.
**Drift:** 90-day vs 60-day dedup window mismatch across bot10 and bot13.
**Verdict:** PARTIAL.

### Bot 14 — gta-maps *(was bot18)*
**Planned scope:** GTA pitcher — drivable-mask bake + render, upload live gated.
**Built:** 49 py, 4 tests, README ✅, voice-pack ✅. 4 workflows (nightly, pitch, upload, monthly-pack).
**Alignment:**
- `scripts/bake_drivable_mask.py` + `src/generator/drivable_mask.py` ✅ (drivable mask present; `data/gta_drivable_mask.npy` was brief's exact filename — not grepped but mask infra exists).
- `.env.example:37`: `BOT14_UPLOAD_LIVE=false` ✅ default false.
- `src/config.py:20`: reads `BOT14_UPLOAD_LIVE` via `get_bool(..., default=False)` ✅.
- Brief's env name `BOT18_UPLOAD_LIVE` is pre-renumber. Current code correctly uses the new prefix. No stale refs found.
- "2 RSC accounts aged ≥7d": not verified in this pass.
**Verdict:** ALIGNED.

### Bot 15 — twitch-analytics *(was bot19)*
**Built:** 33 py, **0 tests**, README ✅, voice-pack per memory. 4 workflows (nightly, pitch, digest, mrr-poll).
**Drift:** No tests; depth-of-build unclear without handoff.
**Verdict:** STUBBED-ish / PARTIAL.

### Bot 16 — music-sfx *(was bot20)*
**Built:** 43 py, **0 tests**, README ✅. 4 workflows (nightly, dispatch, royalty-poll, digest).
**Verdict:** STUBBED-ish / PARTIAL.

### Bot 17 — drop-service
**Planned scope (memory):** Drop servicing (Video Editing + AI UGC), 13-item operator gate list, Feb target $22k net MRR.
**Built:** 47 py, 2 tests, README ✅. 6 workflows (discover, intake-poller, outreach, qa-poller, monthly-payout, weekly-digest).
**Alignment:**
- **No Pinterest integration** — brief's "bot17 shares Pinterest cadence with bot13" is NOT realized.
- Operator-gate list items: not grepped.
**Verdict:** PARTIAL.

---

## 4. Orphan residue report

Searched for pre-renumber / dropped bot references:
- `Programmatic SEO`, `programmatic_seo`, `free_tools`, `API Reseller`, `Micro-SaaS Factory` across `*.py`, `*.md`, `*.yml` — **zero hits.** ✅
- Workflow files for the dropped-old-slot numbers: workflow directory contains `bot10-*`, `bot11-*`, `bot12-*`, `bot15-*` files — but these point at the **new** bots (etsy-pod / fiverr / tiktok-shop / twitch-analytics), not the dropped ones. No orphan residue from old scope.
- `bot18`, `bot19`, `bot20`, `bot21` — **no folders**, no workflows named `bot18-*` / `bot19-*` / `bot20-*` / `bot21-*`.
- Env references: not grep-swept exhaustively here. Bot 14 correctly renames `BOT18_*` → `BOT14_*`.

**Verdict:** No orphan residue detected in the main code/docs/workflow surface. The renumber on 2026-12-05 appears clean.

---

## 5. Top 10 drift items by production impact

1. **`shared/pinterest_cadence_router.py` does not exist** — bot10 and bot17 cannot enforce a joint 10 pins/day TOTAL cap. `shared/resilience/rate_limiter.py:26` even permits 50/day on Pinterest. Risk: account bans if volume grows. **Impact: HIGH**.
2. **Cross-bot shared queue claim is aspirational** — bots 6/9/13/14 do not write into `bot2_content_queue`. If the business model counts on one choke point for brand voice, that's not real yet. **Impact: HIGH**.
3. **Shared suppressions wiring is only half-built** — only bot8 confirmed to consult `shared_outreach_optouts`; "one stop kills all" promise not deliverable until bot1/9 wire in. bot21 doesn't exist. **Impact: HIGH (legal/CAN-SPAM)**.
4. **Bot 10 SimHash Hamming default = 4** (not <8). If brief's "<8" is the spec, current threshold is stricter, potentially over-deduping and shrinking inventory. Needs decision. **Impact: MED**.
5. **Bot 13 SimHash window = 90 days; bot10 = 60 days** — inconsistent dedup windows across image-bot pair. **Impact: MED**.
6. **Bot 15 / Bot 16 have 0 tests.** Shipping-blocker if revenue bots. **Impact: MED**.
7. **Bot 12 (tiktok-shop) slot reused with no handoff doc** — audit cannot verify scope. **Impact: MED (unknown)**.
8. **Bot 17 has no Pinterest wiring** despite shared-cadence assumption. **Impact: LOW–MED** depending on launch plan.
9. **Spec docs (`claude/handoff.md`, `claude/build-handoff.md`, etc.) are missing.** Future audits cannot replay. **Impact: HIGH (governance)**.
10. **Bot 2 has no README.** Only bot without one; only root readme-less module. **Impact: LOW**.

---

## 6. What is ACTUALLY ready to ship vs claimed

**Ready to ship (ALIGNED):**
- Bot 1 intent-hijacker
- Bot 6 clipping
- Bot 7 maps-scraper
- Bot 8 affiliate
- Bot 14 gta-maps
- Shared: `shared/llm/*`, `shared/social/*`, `shared/approval_poll_core.py`

**Partial — ship after focused work:**
- Bot 2 (add README, document that cross-bot queueing is a bot2-local feature)
- Bot 3, 4, 5, 9, 11, 13, 15, 16, 17 (varying test/coverage gaps)

**Drifted — spec reconciliation needed before ship:**
- Bot 10 etsy-pod (Hamming threshold + Pinterest cadence)

**Not built:**
- `shared/pinterest_cadence_router.py`
- Bot 21 (expected absent)

---

## 7. Recommended next actions (ordered by cost/impact)

1. **Restore spec docs.** Put `handoff.md` and the per-bot briefs back in `claude/` (or write a fresh `build-handoff.md` reflecting post-renumber reality). Low cost, unblocks every future audit.
2. **Decide on Pinterest cadence model.** Either build `shared/pinterest_cadence_router.py` (bot10 + bot17 FIFO 60/40, 10/day total), or explicitly document per-account caps and lower the `rate_limiter.py` Pinterest limit from 50 to 10.
3. **Wire bot1 + bot9 into `shared.outreach_optout`.** One import each; makes "global unsubscribe" real.
4. **Resolve bot10 Hamming (4 vs 8) and bot10/13 dedup window (60 vs 90 days).** Ten-line fix once decided.
5. **Add a bot2 README.** Mirrors other 16 bots.
6. **Backfill tests for bot10/15/16** (currently 0/0/0).
7. **Clarify bot12 (tiktok-shop) scope** — write a brief so audit v3 can validate it.
8. **Decide whether the cross-bot `bot2_content_queue` share is actually desired.** If yes, wire bots 6/9/13/14 to enqueue through it. If no, update the brief so future me stops looking for it.

---

## Appendix — audit methodology notes

- Static audit only, no runtime verification. All "runtime enforcement present?" questions are answered "function exists; behaviour not exercised".
- Where the brief referenced docs that don't exist, those checks were adapted using per-bot README/voice-pack + the auto-memory renumber record.
- Grep was used only in read mode. No `find -delete`, no `git` writes, no migrations run.
- Sampling: bot1 (5,724 py files) and bot2 (54) were not fully read — structure + key spec files sampled. All other bots were small enough for shallow scan.
- Spec ambiguities surfaced explicitly: bot12 scope, bot10 Hamming number, cross-bot queueing intent.
