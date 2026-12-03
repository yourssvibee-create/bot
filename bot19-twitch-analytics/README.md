# Bot 19 — Twitch Analytics + Pitcher

**Status:** ⚪ not started · **ETA live:** Dec 9

## One-liner
Finds 10K+ follower Twitch streamers, generates a free personalized growth report, DMs/emails it with a "$29/mo for the live dashboard" upsell. Pure recurring SaaS revenue.

## Flow
1. Nightly 03:00 UTC — Twitch Helix API scrape for 10K+ follower streamers in US/CA/UK/AU/NZ.
2. Pull last 30d stats: avg viewers, peak, follower growth, drop-off, game mix, prime hours.
3. LLM pool writes a 5–7 page personalized growth report PDF.
4. Telegram approval card: streamer handle + report preview + pitch draft.
5. On tap → Resend email (primary) OR nodriver Twitch DM (secondary).
6. If "yes" → Stripe Connect checkout + dashboard login at `streamanalytics.ominvo.com`.
7. Subscriber gets live dashboard + weekly email digest.
8. Hourly cron polls Stripe for MRR; weekly Telegram digest.

## Infra
GHA crons · Supabase (5 tables) · Vercel Next.js dashboard · Stripe recurring subs · Twitch Helix API + EventSub webhooks · Resend email · nodriver for DM fallback.

## Target
50 subs × $29/mo = **$1,450 MRR by Feb**.

## Shared modules
Wires into `shared/`: `resilience/`, `research/`, `llm.py`, `notify.py`, `approval_poll_core.py`, `virality/`, `browser_pool.py`.

## Build note
API-first (~95% Twitch Helix); nodriver is DM fallback only.
