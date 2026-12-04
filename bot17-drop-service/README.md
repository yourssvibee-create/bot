# Bot 17 — Drop Servicing Factory

Video Editing + AI UGC retainer sales. We sell the deliverable, outsource production to vetted Upwork freelancers, pocket the 60–80% margin. No delivery tools owned by us.

## What we sell

| Service | Tier | Price | What client gets | Freelancer pays |
|---------|------|-------|------------------|-----------------|
| Video Editing | Starter | $497 one-time | 5 shorts OR 1 long-form | $100–200 |
| Video Editing | Retainer | $1,497/mo | 8 videos/mo, 2-day TAT | $400–600/mo |
| AI UGC | Starter | $497 one-time | 5 UGC ads | $100 |
| AI UGC | Retainer | $997/mo | 10 UGC ads/mo | $200–500/mo |

## Daily loop (cron)

| When | What |
|------|------|
| 04:00 UTC | `bot17-discover.yml` — scrape YouTubers + DTC brands → score → queue 50 for outreach |
| every 2h | `bot17-outreach.yml` — 3-touch sequence dispatch, rate-limited to 50 DMs/day (15/account/day across Bot 1/8/9/17 pool) |
| every 15m | `bot17-intake-poller.yml` — Stripe webhook results → brief generation → freelancer assignment |
| every 30m | `bot17-qa-poller.yml` — poll freelancer deliveries → Groq QA → human review queue OR client delivery |
| weekly    | `bot17-weekly-digest.yml` — revenue, margin, active deliveries, churn → Telegram |
| monthly   | `bot17-monthly-payout.yml` — reconcile freelancer payouts → batch Wise/Payoneer approval |

## Kill switches (all default OFF)

- `BOT17_LISTING_LIVE` — outbound + Stripe intake off until set to `true`
- `BOT17_PAYOUT_LIVE` — freelancer payouts blocked until set to `true`, AND Telegram batch approval card tapped
- `BOT17_DRY_RUN` — defaults to `true`; flip to `false` after creds land

## Launch gates

See the brief in [this bot's kickoff memo](../../.claude/projects/d--ominvo/memory/bot17_kickoff.md) for the full 23-item checklist (12 operator + 11 code).

## Local dev

```bash
cd bot17-drop-service
poetry install
cp .env.example .env    # fill in real values
poetry run pytest tests/smoke_test.py -v
```

Each smoke check skips (does not fail) while its credential is still a `TODO_` placeholder, so the suite turns green incrementally.
