# Bot 6 — Clipping × 3 Channels

Autonomous clipping factory: mines long-form video (YouTube / Twitch / podcasts)
for viral moments, renders 30-60s verticals, distributes across **12 accounts**
(3 brands × 4 platforms), monetizes via Whop bounties + AdSense.

| Brand | Niche | Email |
|---|---|---|
| Viral Clips | podcasts / interviews | viralclips@ominvo.com |
| GTA6Vault | 80% GTA 6 + 20% other hot titles | gta6vault@ominvo.com |
| Controversies | hot takes | hottakes@ominvo.com |

**Status:** foundation only (scaffold + DB schema). Pipeline layers 3–9 TBD.

## Guardrails

- `BOT6_POSTING_LIVE=false` is the forever default. The publisher raises
  `PermissionError` unless that env is true AND a Telegram approval tap has
  been received.
- Every candidate → every rendered clip → every post goes through a
  Telegram approval card.
- Rate limited at 30% of each platform's documented cap.

## Setup (local dev)

```powershell
cd D:\bot\bot6-clipping
poetry install
cp .env.example .env    # then fill in credentials
poetry run python scripts/apply_migration.py
poetry run pytest tests/ -v
```

## Pipeline (9 layers)

1. Source discovery (YT API, Twitch, Reddit, RSS)
2. Download + transcript (yt-dlp → ffmpeg → Whisper)
3. 4-signal scoring (audio spike, chat spike, keyword hit, engagement velocity)
4. LLM virality score (Groq)
5. Clip render (ffmpeg vertical reframe + caption burn-in + hook overlay)
6. Thumbnail factory (6 variants via Flux + Pillow)
7. Publisher guard (Telegram approval card)
8. Distribution (per-platform Playwright + API fallbacks, reuse bot2 adapters)
9. Metrics + bounty claim (Whop)
