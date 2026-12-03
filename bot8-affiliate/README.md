# Bot 8 — Affiliate Engine

Autonomous affiliate recruitment + commission payout for Ominvo. Scrapes 1k–50k follower SMB/local-biz influencers across X / LinkedIn / YouTube / TikTok / Instagram, auto-DMs via reused Bot 2 sessions, issues tracking codes, pays monthly via Stripe Connect Express.

**Program:** 20% recurring commission on Chad/GigaChad tier subs. **Target by Feb:** 30 active affiliates, $500+/mo attributed MRR.

## Guardrails
- `BOT8_OUTREACH_LIVE=false` by default. DM sender raises `PermissionError` unless env true **and** Telegram approval tap recorded.
- `BOT8_PAYOUT_LIVE=false` by default. Every monthly payout run → Telegram batch approval card with total + per-affiliate breakdown BEFORE any Stripe transfer.
- Commission reconciliation hard-check: Stripe webhook data must match Ominvo DB before payout approval.
- Rate limiter: max 15 DMs/account/day across all platforms (deeply under daily caps — protects Bot 2 accounts).
- Regex blocklist for stop/no/not interested, persisted in Supabase.
- Stripe Connect Express onboarding only — Ominvo never holds affiliate payment details.

## 9-step pipeline per cycle
1. Scrape 5 platforms (Bot 2 sessions + Firecrawl)
2. Groq 5-axis score (niche fit, engagement, cadence, geo, monetization signals) → top 50/day
3. Personalize DM (Groq references prospect's recent post)
4. Telegram approval card
5. Rate-limited dispatch per Bot 2 account
6. Reply monitor + classifier (yes/no/maybe/ignored)
7. Yes → Stripe Connect Express onboarding + unique tracking code + dashboard login
8. Ominvo signup webhook → attribution match → log conversion
9. Monthly: reconcile → Telegram batch approval → Stripe Connect transfers

## Outreach — 3-touch sequence
- **Touch 1 (day 0):** personalized DM — references recent post + offers link + 20% recurring
- **Touch 2 (day 4):** value-add — case study / data point relevant to their audience
- **Touch 3 (day 10):** soft close — "no worries if not a fit, here if you ever want to try"

## Layout (to be built)
```
src/
  config.py              # require_bot_id({"bot8"}) guard
  orchestrator.py        # 9-step cycle
  prospects/             # 5-platform scraper + Groq scorer
  outreach/              # personalizer + dispatcher + reply classifier
  affiliates/            # Stripe Connect Express onboarding + code mint
  attribution/           # signup webhook listener + conversion matcher
  payouts/               # monthly reconciler + batch approval
  dashboard/             # Next.js on Vercel → affiliates.ominvo.com
sql/
  0001_bot8_tables.sql   # 6 tables
```

## Supabase tables
- `bot8_prospects` — scraped influencers with scores + outreach status
- `bot8_outreach` — every DM (platform, touch #, response, timestamp)
- `bot8_affiliates` — signed-up affiliates (Stripe Connect account ID, tracking code)
- `bot8_conversions` — attributed Ominvo signups with affiliate code
- `bot8_payouts` — monthly commission runs with Stripe transfer IDs
- `bot8_rejected` — audit (low score, opt-out, bounced)

## GHA workflows
- `bot8-nightly.yml` — scrape + score + queue outreach
- `bot8-outreach.yml` — every 2h, dispatch next DMs
- `bot8-commission-run.yml` — monthly 1st, Stripe Connect payouts

## Shared infra to reuse
`shared/resilience/` (session_store reuses Bot 2 sessions, rate_limiter, device_profile, account_health, backup_queue), `shared/research/` (Firecrawl), `shared/approval_poll_core.py` (`b8:*` callbacks), `shared/notify.py` cards (prospect_batch, outreach_draft, new_signup, commission_payout, dispute), `shared/llm.py`.

## Secrets (new)
```
BOT8_OUTREACH_LIVE=false
BOT8_PAYOUT_LIVE=false
BOT8_TELEGRAM_CHAT_ID=<new thread>
BOT8_STRIPE_CONNECT_SECRET_KEY
BOT8_STRIPE_WEBHOOK_SECRET
BOT8_OMINVO_API_BASE_URL
BOT8_OMINVO_API_KEY
BOT8_AFFILIATE_DASHBOARD_URL=affiliates.ominvo.com
```

## Dependencies before launch
- Ominvo GigaChad tier live (Dec 6 milestone) — affiliates need something to sell
- Stripe Connect enabled on Ominvo Stripe (one-time, 10-min dashboard config)
- Bot 2 accounts active + healthy ✅

## Launch timeline
- **Dec 1–8:** scaffold code, affiliate dashboard, Stripe Connect integration dry-run (test mode)
- **Dec 6:** Ominvo GigaChad live
- **Dec 9:** flip `BOT8_OUTREACH_LIVE=true`, first live DMs behind approval
- **Dec 10+:** 50 DMs/day, first signups expected within 10–14 days
- **Jan 1:** first commission payout run (Dec earnings)

## 13-step build order
1. Scaffold `bot8-affiliate/` + `require_bot_id` guard
2. Supabase migration for 6 tables
3. Next.js affiliate dashboard (login, stats, code, Stripe Connect onboarding) → Vercel deploy to affiliates.ominvo.com
4. Prospect scraper (5-platform, reuses Bot 2 sessions)
5. Groq 5-axis scorer
6. DM personalizer
7. Telegram approval cards
8. DM dispatcher (rate-limited per Bot 2 account)
9. Reply monitor + classifier
10. Stripe Connect Express onboarding flow
11. Ominvo signup webhook listener + attribution
12. Monthly commission reconciler + batch payout approval
13. GHA workflows + smoke tests

## Runbook

```bash
# install
cd bot8-affiliate && poetry install

# apply schema (once)
psql "$DATABASE_URL" -f sql/001_bot8_schema.sql

# local smoke
poetry run pytest tests/smoke_test.py -v

# per-cmd (also available as GHA workflow_dispatch)
poetry run python -m src.orchestrator discover --per-platform 50
poetry run python -m src.orchestrator qualify
poetry run python -m src.orchestrator outreach
poetry run python -m src.orchestrator reply_poll
poetry run python -m src.orchestrator reconcile
poetry run python -m src.orchestrator digest --affiliates
poetry run python -m src.orchestrator nudge_dormant
poetry run python -m src.orchestrator webhook_server --port 8008
```

### Flipping live (prod)
1. Verify dry run: `BOT8_OUTREACH_LIVE=false` → at least 3 Telegram cards approve → nothing was actually sent (`bot8_outreach.sent_at` NULL).
2. Set repo variable `BOT8_OUTREACH_LIVE=true` in `.github/variables`.
3. Approve one card → confirm the DM lands on the receiving account.
4. Monthly payout: keep `BOT8_PAYOUT_LIVE=false` through Dec reconcile dry-run. Flip to `true` only for Jan 1 run, after inspecting the pending `bot8_payouts` rows.

### Debugging a banned account
- Check `bot8_outreach.failed_reason` for the offending row. If 3+ in 24h on the same `sent_via_account`, mark that account dormant in `shared.session_store` and the cap-splitter will route to the next tag automatically.

### Adding a new prospect source
- Drop a new module into `src/discover/`, export `scrape(limit: int) -> list[RawProspect]`, add it to `discover/__init__.py::run_all`.
