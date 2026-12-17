# Bot 15 — Twitch Analytics + Pitcher Voice Pack

Status: scope locked 2026-12-04. Pre-launch; all outbound dry-run until `BOT15_OUTREACH_LIVE=true`.

**Renumber note:** README header reads "Bot 19" (pre 2026-12-05 renumber). Current env prefix is `BOT15_`.

## What Bot 15 is

Twitch Helix API scrapes 10K+ follower streamers in US/CA/UK/AU/NZ → pulls 30-day stats (avg viewers, peak, follower growth, drop-off, game mix, prime hours) → LLM writes a 5–7 page personalized growth report PDF → Resend email (primary) OR nodriver Twitch DM (secondary) delivers the free report with a `"$29/mo for the live dashboard"` upsell → Stripe Connect subscriptions → live dashboard at `streamanalytics.ominvo.com` + weekly email digest.

**Monetization:** SaaS MRR. Target: 50 subs × $29/mo = **$1,450 MRR by Feb 2027**.

## Voice — the one rule

**Analyst, not salesperson.** The free report is the pitch. The email body gives away the reports' top 3 findings in plain prose; the dashboard is the "want this updated weekly?" ask at the end. Streamers ignore marketing emails but open analyst-style write-ups because they're already measuring themselves.

Three rules every outbound must pass:

1. **The streamer's name and one specific stat in the first line** — "Hey Jen — your avg viewers climbed 34% in Nov but you're losing them in the 2nd hour. Here's why." Groq writes this from the actual report, never a template with slot variables visible.
2. **Finding → implication → one lever.** Each of the 3 findings in the email body names a metric, what it means, and the single change we'd test. Not a listicle.
3. **Soft ask at the end, with a free-not-paid framing** — `"If you want this report refreshed every Monday morning, the dashboard is $29/mo. If not, this one's yours to keep."` No urgency, no scarcity, no false deadlines.

## Ominvo umbrella values still apply

- **We-not-I.** "We analyzed 30 days of your stream data …" / "Our team is based in …". Never "I noticed" / "I built this tool for streamers".
- **US English only.** `analyzed` not `analysed`; `optimize`, `color`.
- **Transparent about the data source and the AI.** Report footer names Twitch Helix as the data source and notes that commentary is LLM-assisted and reviewed. "Our" tool, not magic.
- **No banned claims.** Never guarantee follower growth, viewer growth, or revenue. Numbers in the report describe past stream data only; recommendations are phrased as "test this" / "consider this", never "do this and you'll grow 40%".

## Blocked topics (hard gate)

- No mention of Twitch TOS workarounds, viewbotting, chat-botting, follow-for-follow, VPN-ban-bypass, bot-follower-removal services. Report fails the pre-send gate if any of those phrases appears.
- No mention of competitor streamers by name in a comparative way ("you're falling behind X") — streamers find it creepy and it kills reply rate.
- No DMs to streamers under 18 (Twitch profile birthday scrape mandatory where visible; when missing, skip rather than guess).
- No political / religious / health-advice content in reports.
- No scraping of email addresses from Twitch profile-linked social accounts beyond the streamer's own Twitch email (where exposed by Helix) and their listed business inquiry email on their panel.

## Cadence

- **Scrape + score:** nightly 03:00 UTC.
- **Report generation + Telegram approval:** 05:00 UTC daily grid card.
- **Outreach:** 09:00–14:00 local time to streamer's region, 30 reports sent per day max in Week 1, ramp +10/week to 100/day ceiling by Week 5.
- **Follow-ups:** `+7d`, `+21d`, then STOP. A streamer with no reply after 3 touches enters 90-day cooldown.
- **Weekly MRR poll:** hourly Stripe sync, weekly Telegram digest.

## Rate limits + account separation

| Target | Daily cap | Notes |
|---|---|---|
| Resend email outbound | 100/day | Primary channel; Bot 15-dedicated sending domain (`stream-analytics.ominvo.com`) |
| Twitch nodriver DM | 20/day | Secondary fallback only; high ban risk |
| Twitch Helix API | Within rate-limit budget | Shared app credentials; back off on 429 |
| Stripe Connect webhooks | n/a | Subscriber-side events |

Sending domain is **separate** from the main Ominvo transactional domain to isolate reputation if a streamer flags us.

## Guardrail: `BOT15_OUTREACH_LIVE=false` by default

- Outreach worker raises `PermissionError` unless env true AND per-report Telegram approval tap recorded in `bot15_reports.approved_at`.
- A streamer who has unsubscribed (via the mandatory List-Unsubscribe header or a `shared_outreach_optouts` match on `platform=email`+handle=lowercased-address) is skipped before send.

## Winner / loser gates

- **Winner:** streamer converts to paid in first 14 days → trigger the "winner playbook": invite to a Discord community, offer a free month of a referral credit to their fellow streamers, generate 2 lookalike-streamer reports in their same game vertical.
- **Loser:** streamer opens report email but doesn't reply in 21 days → enter 90-day cooldown after the 3rd touch; mark pitch angle as cold in `bot15_pitch_performance` for that game vertical.
- **Churn:** subscriber cancels → send one "what went wrong" email (no discount offer); if no reply, mark reason=unknown. Do not DM Twitch about it.

## FTC / CAN-SPAM compliance

- Every email includes a plain-text `List-Unsubscribe` header AND an in-body unsubscribe link.
- Sender identity (name + physical address) in the footer of every email.
- No `"re:"` subject-line spoofing; subject must describe the content (e.g. `"Your Nov Twitch analytics: 3 findings"`).
- Reply inbox monitored; "unsubscribe" / "stop" / "remove me" phrases auto-record to `shared_outreach_optouts` via the shared opt-out module.

## Shared infra

- Telegram approvals via `shared/approval_poll_core.py` — callback prefix `b15:`.
- LLM via `shared/llm/router.py` — Bot 15 caps: `BOT15_LLM_DAILY_SOFT=1200` (reports are the heaviest LLM users in the fleet), hard cap 2400.
- Email: Resend; DNS + DKIM already provisioned per Day 18.
- Dashboard: Next.js at `streamanalytics.ominvo.com` (Vercel).
