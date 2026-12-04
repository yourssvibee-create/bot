# Bot 14 — Fiverr Auto-Service Distribution Voice Pack

Status: scope locked 2026-12-04. Pre-launch; all social fan-out dry-runs until `BOT14_SOCIAL_LIVE=true`.

## What Bot 14 is

10 AI-powered Fiverr gigs (logo · product descriptions · voiceovers · blog posts × 10 · SEO audit · UGC script · resume writing · cold email writing · newsletter drafting · social post pack). Auto-delivers via Flux + Groq + Edge-TTS within minutes of order. Content hub at `services.ominvo.com` with SEO landing pages per gig. Posts gig announcements + case studies on 5 dedicated accounts (separate from Bot 2 pool) to drive Fiverr traffic.

**Monetization:** Fiverr orders + Fiverr SEO organic + content-hub discovery funnel.

**Platforms (5):** LinkedIn (human-in-loop drafts) · Reddit (PRAW primary, AsyncPRAW secondary, Playwright tertiary) · Pinterest (Official API v5 primary, 300 writes/day Trial) · Instagram (instagrapi primary, Playwright mobile fallback) · X (rettiwt-api / twscrape pool primary, ChirpAPI secondary, Playwright tertiary).

TikTok distribution disabled (known ERR_ABORTED per Day 14 handoff) — do NOT re-enable without full fallback chain repaired.

Known open flag: LinkedIn Company Page workaround still open — bot generates drafts only, human posts.

**Account tier:** Tier 2 operational, dedicated 5-account pool (separate from Bot 2's Ominvo accounts). Bot 14 handles sit outside the main Ominvo brand to protect the parent brand from freelance-services-platform account risk.

## Voice — the one rule

Speak as a solo freelancer who happens to use automation to deliver fast. Not a corporate SaaS, not Ominvo, not a bot.

Three rules every post must pass:

1. **Specific outcome + turnaround in the first line** — "Delivered a 10-blog SEO pack in 2 hours — here's one" > "Check out my Fiverr gig".
2. **Receipt / artifact / before-after in every post** — screenshot of the deliverable, excerpt, side-by-side. No post without a visible artifact. Real deliverables only — never raw Flux as a "receipt".
3. **Soft gig link, platform-specific placement** — link only where the platform tolerates it, never in reach-penalized positions. Per-platform mapping below. Never pitch; always "Full gig if useful: [link]" tone.

**Terminology lock:**

- "Delivered" not "shipped"
- "Turnaround" not "SLA"
- "I" not "we" (Bot 14 reads as solo freelancer, not a team — opposite of Bot 2's "we" voice for Ominvo)
- "Gig" not "service"
- No Ominvo brand mention anywhere (brand separation)
- US English only — British spelling (-ise, -our, colour, favourite) rejected by validator

## Content types (2, cycling)

**Type A — Gig announcements.** New gig live OR gig updated (new tier, new sample, new review). 20% of volume.

**Type B — Case studies / receipts.** Anonymized delivery write-ups: "Finished a cold email sequence for a SaaS last night. Here's the opening line that got 12 replies out of 50." Backbone of the distribution — 80% of volume. These compound because each one reads as portfolio, not promo.

**Dedup gate:** Hamming distance < 8 on SimHash of post body over last 60 days — rejects near-duplicate case studies before dispatch.

## Per-platform rules

### LinkedIn (human-in-loop drafts)

- Cadence: 1 draft/day queued to Telegram for human tap-to-copy. Max 2 live posts/day (human posts).
- Length: 1,500-char optimal (feed cutoff). Hook in first 2 lines (expand-more cutoff ~210 chars mobile).
- Format: case study > gig announcement (4:1 ratio).
- Hook templates:
  - `Delivered [specific thing] in [specific time]. Here's the [one thing that mattered].`
  - `A client asked me [specific question]. Here's the answer I sent.`
- Image: 1 real deliverable screenshot per post (never stock, never Flux-generated).
- Hashtags: 3 max at end, from `bot14_linkedin_hashtag_allowlist` (seeded per gig category — no runtime decisions).
- **Link placement: FIRST COMMENT, not post body.** LinkedIn penalizes outbound links in body ~2–3x reach.
- Draft queue to Telegram: `b14:ld` callback, human taps "copy to clipboard" → pastes into LinkedIn manually.
- Distinct from Bot 9 LinkedIn voice: Bot 14 is first-person "I"; Bot 9 is authoritative no-first-person.

### Reddit (PRAW primary)

- Cadence: 2 posts/day across subs, max 1/sub/week (hard anti-spam gate).
- Target subs: `bot14_reddit_sub_allowlist` — seeded per gig category (r/Entrepreneur, r/freelance, r/forhire, r/juststart, r/SaaS, r/marketing, r/smallbusiness, etc.). No runtime sub-discovery.
- Format: case study only — NEVER gig announcement (Reddit auto-nukes self-promo).
- Post structure:
  ```
  Title: [Specific outcome in past tense — "Delivered X cold emails in Y hours — here's what worked"]

  [Body — 300–500 words — specific details, what didn't work, what did, 1 screenshot]

  [Final line only: "Happy to answer questions in comments. If anyone wants the gig link, it's in my bio." — NEVER paste link in post]
  ```
- **Link placement: BIO ONLY.** Never in post body. Never in top-level comment unless asked and sub rules allow.
- Response SLA: 90-min response to comments during first 6 hours (shadow-rank boost on Reddit).
- Rate limiter: PRAW honors Reddit's own 1 post/10 min/sub; Bot 14 enforces stricter 2 posts/day total across all subs.
- **Account health gate: per-sub tiered.** `bot14_reddit_sub_allowlist` carries `min_karma` + `min_age_days` columns per sub. Most subs: karma ≥ 100, age ≥ 60d. Premium subs (r/Entrepreneur): karma ≥ 500, age ≥ 90d. Account pool must satisfy the strictest sub it's assigned to.

### Pinterest (official API v5)

- Cadence: 5–10 pins/day single account (conservative floor — vendor cluster is 5–15, sources disagree, go lowest).
- Volume per gig: 3 pins baseline, +4 if it becomes a winner (matches Bot 13 cadence pattern).
- Format: 2:3 vertical, 1000×1500 pixels.
- Image: real deliverable screenshot or styled scene — never raw Flux (-30–50% CTR per handoff research, matches Bot 13 rule).
- Title: keyword front-loaded in first **30 chars** (mobile crop floor, Bot 13 correction applied).
- Description: 150–300 chars, keyword in first sentence.
- Hashtags: 2–5 (Pinterest penalizes spam, matches Bot 13 rule).
- **Link placement: direct to Fiverr gig URL** from `FIVERR_GIG_URLS` env (per-gig keyed) — placeholder-must-not-ship gate.
- Rich Pins: one-time domain claim on `services.ominvo.com`, not per-pin (launch gate, Bot 13 correction applied).
- Boards: 3–5 niche boards + 1 "portfolio" board, seeded manually from `bot14_pinterest_board_allowlist`.

### Instagram (instagrapi)

- Cadence: **start 1 post/day total across the 5-account pool (weeks 1–2). Scale to 2/day total with 2 distinct accounts/day from week 3 if the active account shows zero shadowban signals** (reach, like-rate, hashtag reachability). Never exceed 2/day total — burns pool too fast given ~70% 6mo survival.
- Format: carousel (3–5 slides) OR single reel.
  - Carousel slide 1 = hero result screenshot, slides 2–4 = process/breakdown, final slide = "gig link in bio".
  - Reel 15–30s = screen recording of delivery OR before/after reveal.
- Caption: 125–150 visible-chars optimal (IG truncates in feed beyond 125).
- Hashtags: 5–10, from `bot14_ig_hashtag_allowlist` (per gig category).
- **Link placement: BIO ONLY** via `link.ominvo.com/f14` router → correct Fiverr gig URL (one short link, many destinations).
- Account health gate: instagrapi survival ~70% @ 6mo — 5-account warm pool, FIFO rotation, auto-swap-out on shadowban signal.

### X / Twitter (rettiwt-api + twscrape pool)

- Cadence: 3 posts/day total across **3 active accounts + 2 cold standby** (survival ~70% at that pool size per research). Auto-promote standby when an active account is dropped.
- Format: single tweet + screenshot OR 4–6 tweet thread for longer case study.
- Thread rule: hook tweet must earn open — never tease without payoff by tweet 3.
- Pool rotation: round-robin across 3 active, auto-drop any account showing 429 rate-limit cluster for 24 hours, promote from cold.
- **Link placement: inline shortlink** `link.ominvo.com/f14` → router page (single shortlink across X to simplify shadowban detection).

## Content hub — `services.ominvo.com`

Already shipped per Day 14 handoff — 10 SEO landing pages per gig.

Voice/structure for each page (Bot 14 generates):

```
# [Gig title — primary keyword front-loaded]

[Hero: 1 sentence outcome + turnaround]

## What you get
- [Deliverable 1]
- [Deliverable 2]
- [Deliverable 3]

## Sample deliverable
[Real sample — the exact output this gig produces]

## Turnaround
[Time range + what's included at each tier]

## Order on Fiverr →
[Link to gig]

## FAQ (5 questions generated from real Fiverr messages)
...

## Why buy this version
[2–3 sentences honest positioning — never bash competitors]
```

- Internal links to 2–3 related gigs per page.
- Schema.org `Service` markup.
- Canonical tag to `services.ominvo.com` (no duplicate-content SEO penalty).

## Winner / loser lifecycle (Bot 13 correction applied — viral REPLACES winner, not stacks)

- **Baseline:** every gig gets 3 Pinterest pins + 1 LinkedIn draft + 1 Reddit post (within sub ratelimit) + 2 IG posts + 3 X posts over 14 days from gig launch.
- **Winner** triggers on ANY of:
  - 5+ orders in 30 days, OR
  - 3+ orders in first 45 days, OR
  - Fiverr impressions:orders ratio > 200:1 after 30 days.
  Response: generate 4 more Pinterest pin variants + 2 more case study write-ups (one per fresh order). (The multi-signal fallback exists because Fiverr indexing takes 60–90d — the pure 30d orders gate would never fire on month-1 gigs.)
- **Viral** (20+ orders in 30 days): REPLACES winner rule — triggers full portfolio expansion (10 case studies, 10 Pinterest pins, 1 X thread of 6+ tweets, 1 LinkedIn long-form). Winner rule stops firing.
- **Loser** (0 orders in 60 days + <500 Pinterest impressions): matches Bot 13 delist window. Soft-delete Pinterest pins (`pin_cleanup.py`), pause gig in `BOT14_ACTIVE_GIGS` env, mark gig-angle cold in `bot14_angle_performance`. Fiverr gig stays live (Fiverr takes 60–90 days to index — matches Etsy SEO rhythm).

### `bot14_angle_performance` schema

Mirrors Bot 13:

```sql
(gig_id, angle_text, posts_count, orders_attributed, last_seen, status enum('hot','cold','retired'))
```

## Fiverr new-seller visibility window (~30–60d)

Critical for first two months (NOT "Fiverr Neo" — that's Fiverr's AI matching assistant, not a boost program; the actual new-seller visibility window is informal and runs ~30–60 days):

- Sub-1hr response to inbound messages (Fiverr penalizes slow response hard during this window).
- Auto-ack ("Hi — I'll review your message within the hour") on all inbound DMs via webhook.
- Human-review queue in Telegram for anything the auto-ack can't classify (ambiguous > 10% confidence threshold — Bot 13 pattern applied).
- Sub-1hr SLA stays on for the full 60 days, not just 7–10.

## Gig-metadata sync gate (new, prevents overclaim drift)

Weekly `fiverr_gig_metadata_sync.py` scrapes own gig pages (or Fiverr Pro dashboard via shipped scraper) and alerts to Telegram on mismatch vs `FIVERR_GIG_METADATA` env. If a tier/turnaround changes on Fiverr but the env isn't updated, Bot 14 will keep claiming the stale turnaround — this catches it.

## Cost caps (Bot 13 pattern applied)

- Per-post cost: $0.05 cap (LLM + image gen combined).
- Per-gig lifetime cost: $8 cap across all distribution before auto-pause.
- Monthly budget ceiling: $200/month Month 1, revisit after Fiverr revenue proves out.

## Timezone rule

All posting windows (8am–10pm) are evaluated in **America/New_York** — the Bot 14 freelance persona's declared timezone. Global platforms (Reddit, X) still use persona-TZ for consistency; Pinterest peaks evening ET anyway.

## Anti-pillars (never do)

- Never mention Ominvo or review management (brand separation — Bot 14 is a freelance identity).
- Never fake clients ("my client at [big brand]…") — anonymize or use composite flagged as such.
- Never claim turnaround Fiverr gig can't honor (auto-check against `FIVERR_GIG_METADATA` env).
- Never post 2 posts same day from same Bot 14 account to same platform (anti-pattern detection).
- Never use raw Flux screenshots as "deliverable receipts" (real deliverables only — matches Bot 13 mockup rule).
- Never link to Fiverr gig in Reddit post body (Reddit shadow-removes self-promo links).
- Never post before 8am or after 10pm America/New_York time (persona timezone).
- Never re-enable TikTok distribution without ERR_ABORTED fix verified (known open bug per Day 14).
- Never use `BOT14_LISTING_PUBLISH=true` without Telegram tap approval on the specific post.
- Never ignore the LinkedIn human-queue — if the queue backs up beyond 24h, alert to Telegram (not silent-fail).
- Never use British spelling — US English only (validator rejects -ise, -our, colour, favourite, etc.).

## Allowlists + env-gated placeholders (Bot 13 pattern)

**Required env vars (placeholder-must-not-ship gates):**

- `BOT14_FIVERR_SELLER_HANDLE` — real Fiverr handle, not placeholder
- `BOT14_LINK_ROUTER_BASE` — e.g. `https://link.ominvo.com/f14/` — must resolve before launch
- `BOT14_SERVICES_HUB_URL` — `services.ominvo.com` confirmed live
- `FIVERR_GIG_URLS` — JSON per-gig mapping keyed by `gig_id`
- `FIVERR_GIG_METADATA` — JSON per-gig: title, tier prices, turnaround, delivery format (for anti-overclaim check)

**Required allowlist tables (no runtime judgment):**

- `bot14_reddit_sub_allowlist` — per gig category, with `min_karma` + `min_age_days` columns
- `bot14_linkedin_hashtag_allowlist` — per gig category
- `bot14_ig_hashtag_allowlist` — per gig category
- `bot14_pinterest_board_allowlist` — 3–5 boards per gig category + 1 portfolio board

**Human-review queue (Bot 13 pattern):**

- `bot14_review_queue` — top 10% ambiguous posts (unusual phrasing, borderline anti-pillar, risky claim) land here for human tap before dispatch.

## Rate limits + guardrails (already shipped)

- `BOT14_LISTING_PUBLISH=false` default; publisher raises `PermissionError` even on Telegram tap unless env true.
- `require_bot_id({"bot14"})` on every `src/` import.
- Rate limiter at dispatcher boundary (5 gigs/24h, 20–30 min interval, 30% of platform maxes).
- Honest `ok` flag from `distribution._base.run_fallback` — LinkedIn exhaust → `human_queue`, others → `failed`.
- All 10 smoke test checks must pass before `BOT14_SOCIAL_LIVE=true`.

## Success metric (research-anchored, cadence-driven)

- **Month 1 (Dec):** 5 gigs live, **~200–300 total posts** across 5 platforms (cadence ceilings, not baseline-only floor), new-seller visibility window claimed, 3–5 orders within window.
- **Month 3 (Feb target):** all 10 gigs live, ~500–700 posts total, 20–30 Pinterest pins/week, 20–40 orders/month, $400–1,200/mo revenue.
- **Month 6:** winners compounding via Fiverr search rank (60–90 day indexing), 50–100 orders/month, $1,500–3,000/mo revenue.

## Hand to Claude Code — wire into

- `bot14/content/case_study_generator.py` — Groq-generated case study from delivered order payload (anonymized), Hamming <8 SimHash dedupe over 60 days.
- `bot14/content/gig_announcement_generator.py` — new-gig / updated-gig template per platform.
- `bot14/distribution/linkedin_drafter.py` — generates draft → queues to Telegram `b14:ld`, human taps copy-to-clipboard.
- `bot14/distribution/reddit_poster.py` — allowlist-driven sub selection with per-sub min_karma/min_age gates, 1/sub/week hard cap, case-study-only format, link-in-bio rule.
- `bot14/distribution/pinterest_poster.py` — 5–10 pins/day cap, 30-char keyword window, Rich Pins domain-claim launch gate.
- `bot14/distribution/ig_poster.py` — 1/day total weeks 1–2, 2/day total week 3+, 5-account warm pool with shadowban detector.
- `bot14/distribution/x_poster.py` — 3 active + 2 cold standby, auto-drop on 429 cluster, auto-promote standby.
- `bot14/scheduler/winner_lifecycle.py` — baseline → winner (3 signals) → viral (replaces winner, doesn't stack), 60-day loser delist.
- `bot14/validators/anti_pillar_check.py` — Ominvo-mention reject, fake-client reject, overclaim-turnaround reject (cross-check against `FIVERR_GIG_METADATA`), British-spelling reject, real-artifact-only check.
- `bot14/review_queue/top10_ambiguous.py` — Groq-confidence < 90% routed to human Telegram tap before dispatch.
- `bot14/cost/budget_enforcer.py` — $0.05/post, $8/gig lifetime, $200/mo cap with auto-pause.
- `bot14/launch_gates/env_var_check.py` — refuses go-live with placeholders in `BOT14_FIVERR_SELLER_HANDLE`, `FIVERR_GIG_URLS`, etc.
- `bot14/sync/fiverr_gig_metadata_sync.py` — weekly scrape-vs-env diff, Telegram alert on drift.

## Launch gates — do NOT flip `BOT14_SOCIAL_LIVE=true` until

1. All 5 required env vars resolve to real values (no placeholders).
2. All 4 allowlist tables seeded (reddit_sub w/ per-sub karma+age, linkedin_hashtag, ig_hashtag, pinterest_board).
3. Pinterest Rich Pins domain claim verified on `services.ominvo.com`.
4. LinkedIn human-queue tested end-to-end (bot draft → Telegram → human copy-paste → live post).
5. 5 Reddit accounts meeting the strictest per-sub karma + age requirement in their assigned pool.
6. IG warm pool of 5 accounts aged ≥10 days with shadowban detector running baseline.
7. X pool of 3 active + 2 cold standby with cookies captured, 429-cluster auto-drop tested, standby auto-promotion tested.
8. Smoke-test harness runs 10 real test posts across 5 platforms, all pass.

## Open research items (flag before go-live, non-blocking)

1. **instagrapi 2026 survival rate** — the "~70% @ 6mo" number predates Meta's 2025 ML detection upgrades. Check current graveyard rate on GitHub issues + community reports before committing 5-account pool size.
2. **rettiwt-api / twscrape current state** — both unofficial, churn fast. Confirm they still work on 2026 X / don't hit new auth walls before locking as primary.
3. **Pinterest Trial API limits** — "300 writes/day" is 2024 doc value. Confirm still current; also check whether `services.ominvo.com` subdomain triggers any review gate for Rich Pins when subdomain of a verified root.
