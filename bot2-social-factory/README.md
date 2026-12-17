# Bot 2 — Social Factory

Ominvo's house voice on 14 platforms. A nightly content pipeline drafts
posts, pushes them through anti-pillar gates, routes each item to its
target platforms via `bot2_content_queue`, and dispatches through
either API adapters (where keys exist) or Playwright adapters (where
they don't). Approval is a single Telegram batch per night.

**Platforms covered (14):** bluesky, facebook, instagram, linkedin,
medium, nextdoor, pinterest, producthunt, quora, reddit, threads,
tiktok, x, youtube.

## Guardrails
- `BOT2_POSTING_LIVE=false` by default. Dispatchers raise
  `PermissionError` unless env true **and** a Telegram approval tap
  (`/bot2_approve_today`) is recorded for the content window.
- Every draft passes `src/anti_pillar.py` before it reaches the queue.
- No `.env` secrets are ever logged; adapters mask tokens first/last-4.

## Anti-pillar voice rules (hard gates)
1. **We-not-I.** Ominvo is a team speaking. Top-level `"I "` / `"my "`
   / `"me "` framing Ominvo as a solo founder → reject. "I" inside a
   quoted customer line is fine.
2. **US English only.** `apologise`, `colour`, `optimise`, `realise`,
   `recognise`, `organisation` → reject.
3. **No banned claims.** Never say Meta / Facebook reviews / Instagram
   reviews / Trustpilot / Yelp are supported — those are coming soon,
   not shipped.
4. **No hype openings.** `🚀 Just launched`, `Big news:`,
   `Excited to announce` → reject.
5. **No fake vulnerability.** `Nobody wanted to hire me so I built
   this`, `I almost gave up` → reject.
6. **No AI listicle phrasing.** `10 ways to…`, `Top 7 tips for…`,
   `Here are 5 reasons` → reject.
7. **No 3+ emoji stuffing.**

## Pipeline
1. **Generate** — `src/content_generator.py` drafts N posts/day from
   recent news, Trustpilot angles, and Ominvo product updates. Rows
   land in `bot2_content_queue` with `status='queued'`.
2. **Anti-pillar gate** — rejects or rewrites failing drafts before
   approval.
3. **Telegram approval** — `/bot2_approve_today` flips `queued` →
   `approved`. `src/telegram_approve.py` handles the command.
4. **Platform routing** — `src/platform_router.py` reads approved
   rows, fans out to each row's `target_platforms[]`.
5. **Dispatch** — api adapter when available, playwright adapter
   otherwise. Per-platform rate limits in
   `shared/resilience/rate_limiter.py`.
6. **Log** — `bot2_dispatches` records every successful post with
   its platform url and post id.

## Runbook

```bash
cd bot2-social-factory && poetry install
psql "$DATABASE_URL" -f supabase/migrations/20261120000000_bot2_schema.sql

poetry run python -m workers.nightly_run        # drafts + enqueues
poetry run python -m src.platform_router        # dispatches approved
```

## Workflows
- `.github/workflows/bot2-nightly.yml` — nightly generate + dispatch.

## Shared integration
- Approvals routed through `shared/approval_poll_core.py`.
- Playwright adapters use `shared/playwright_base.py` session store.
- Anti-pillar voice rules are the Ominvo umbrella — other bots that
  publish content may reuse this module (currently they do not import
  it; see `claude/audit-day19.md`).

## Current status
See `claude/build-handoff.md` for the authoritative status per bot.
Day 19 verdict: **PARTIAL** — all 14 adapters present across api +
playwright dirs, queue table present, anti-pillar gate implemented.
Cross-bot share (bots 6/9/13/14 enqueuing into `bot2_content_queue`)
is not yet realized.
