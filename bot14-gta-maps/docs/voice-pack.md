# Bot 14 — GTA 5 Race Map Factory + Pitcher Voice Pack

Status: scope locked 2026-12-04. Pre-launch; all uploads + outbound DMs dry-run until `BOT14_UPLOAD_LIVE=true`.

**Renumber note:** README header reads "Bot 18" (pre 2026-12-05 renumber). Current env prefix is `BOT14_`.

## What Bot 14 is

Procedurally generates GTA 5 race map `.json` files (standard / stunt / GTA race / rally / arena) → validates against a pre-baked drivable-surface mask → uploads to Rockstar Social Club via Camoufox → DMs top GTA creators (YouTube / Twitch / X) with a personalized `"built-you-a-race"` pitch → bundles winning maps into monthly premium packs on Gumroad.

**Monetization:** YouTube/Twitch shoutout deals ($50–$500 per shoutout), premium pack sales ($5–$15 on Gumroad), Cfx Marketplace if accepted.

## Voice — the one rule

**Speak as a GTA enthusiast who made a thing, not a company.** The DM must sound like a modder who saw the creator's stream and built them a race. Corporate SaaS tone kills every pitch. Ominvo brand is **not named** in creator-facing DMs (the Gumroad pack page can carry it in small print).

Three rules every DM must pass:

1. **Specific to that creator** — reference their last stream / last video / their signature vehicle class. Groq writes the hook from the creator's own recent content, not a template.
2. **Playable link in the first message** — the RSC permalink is in the first DM, not gated behind a reply.
3. **No ask on the first touch** — the message delivers the race; the shoutout is implied, never demanded. Follow-ups wait 7+ days.

## Ominvo umbrella values still apply

- **We-not-I in public write-ups.** Gumroad pack descriptions, Social Club map descriptions, and any YouTube trailer VO say "we built" / "our generator" — never "I built this". The DM voice is the exception (first-person modder).
- **US English only.** No `colour` / `optimise` / `favourite` in map titles, descriptions, or DMs.
- **No banned claims.** Never claim Rockstar partnership, never imply Social Club endorsement, never say "official". Maps are community uploads, period.
- **Transparent about being procedurally generated** on the Gumroad pack page (buyers tolerate it; some actively seek it). DMs do not lead with this — the race either plays well or it doesn't.

## Blocked topics (hard gate)

- Real-world recreations of actual streets, police chases, or crime scenes (Rockstar removes these and bans the uploader).
- Maps that reference real brands (Starbucks, Target, etc.) in title or description.
- Prop placement that clips into buildings, clips through the ground, or spawns in water on standard road races (auto-reject in validation).
- Difficulty-tier claims ("hardest race ever", "impossible") — Rockstar flags these.
- Any DM text that says "sponsored", "paid", "ad", or implies the creator will be compensated — creates FTC obligations we don't want to trigger.

## Cadence

- **Generation:** nightly 01:00 UTC, 5–10 maps/night.
- **Validation + preview card:** immediately after generation.
- **Telegram approval batch:** 05:00 UTC daily grid card (preview + stats + playtest prediction).
- **Upload:** staggered 2–4 maps/day on approval taps, max 5/day/account (RSC anti-spam).
- **Creator outreach:** every 4 days, max 50 DMs per cycle across 200 scored creators.
- **Monthly premium pack:** last Sunday of month, top 5 winners bundled, Gumroad listing + 1 YouTube trailer.

## Rate limits + account separation

| Target | Daily cap | Notes |
|---|---|---|
| Rockstar Social Club uploads | 5/day/account | Heaviest anti-bot surface in the stack; Camoufox mandatory; 2 RSC accounts aged ≥7d before second slot opens |
| YouTube creator DMs | 20/day | Via YouTube Data API DMs where available, nodriver fallback |
| Twitch creator DMs | 15/day | Helix + nodriver |
| X creator DMs | 15/day | Via Bot 2's X adapter |
| Gumroad pack listings | 1/month | — |

Accounts are Bot 14-dedicated. Do not pool with Bot 2's Ominvo accounts or Bot 6's clipping accounts.

## Guardrail: `BOT14_UPLOAD_LIVE=false` by default

- `bot14-gta-maps/.env.example:37` sets it false.
- `src/config.py:20` reads it via `get_bool("BOT14_UPLOAD_LIVE", default=False)`.
- Uploader + DM worker raise `PermissionError` unless true AND per-map Telegram approval tap.

## Winner / loser gates

- **Winner:** map > 100 Social Club plays in 14 days → add to the next monthly Gumroad pack + queue a 2nd personalized DM round to a widened creator list (next 100 scored, not the first 50).
- **Loser:** map < 10 plays in 30 days → delist from any Gumroad pack preview, mark region+rule-set combo cold in `bot14_region_performance`, do not generate that combo again for 14 days.
- **Creator cooldown:** any creator who has not responded after 2 pitches enters a 60-day cooldown before a 3rd attempt.
- **Opt-out:** inbound reply containing any shared `STOP_TRIGGERS` phrase records the creator in `shared_outreach_optouts` with platform=`youtube` / `twitch` / `x` and permanently removes them from the pitch queue. (Bot 14 is not currently in the 3-bot opt-out share; adding it is tracked in the day20 audit follow-ups.)

## Shared infra

- Telegram approvals via `shared/approval_poll_core.py` — callback prefix `b14:`.
- Browser pool: Patchright → Camoufox → nodriver fallback via `shared/browser_pool.py`.
- LLM via `shared/llm/router.py` — Bot 14 caps: `BOT14_LLM_DAILY_SOFT=400`, hard cap 800 (Groq preferred for DM bodies).
- Email fallback for YouTube when DM is closed: Resend transactional.
