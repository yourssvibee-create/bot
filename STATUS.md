# Bot Status

🟢 = complete · 🟡 = scaffold complete, pending API creds · ⚪ = not started

- 🟢 bot1-intent-hijacker
- 🟡 bot2-social-factory
- 🟡 bot3-digital-products
- 🟡 bot4-dropship
- 🟡 bot5-faceless-video
- 🟡 bot6-clipping
- 🟢 bot7-maps-scraper
- 🟡 bot8-affiliate
- 🟡 bot9-newsletter
- 🟡 bot13-etsy-pod
- 🟡 bot14-fiverr
- 🟡 bot16-tiktok-shop
- 🟡 bot17-stock-photo
- 🟡 bot18-gta-maps
- 🟡 bot19-twitch-analytics
- 🟡 bot20-music-sfx

> 2026-12-03 swap: bot10-pseo, bot11-free-tools, bot12-ai-api killed from queue; replaced with bot18/19/20.
> Final stack: 1, 2, 3, 4, 5, 6, 7, 8, 9, 13, 14, 16, 17, 18, 19, 20 = 16 bots + 3 sidecars.

## What "🟡 scaffold complete" means

Every 🟡 bot ships: `pyproject.toml`, `src/{config,llm,notify,approval_handler,orchestrator}.py`, per-feature sub-packages, SQL migration under `sql/`, Telegram approval callbacks, and GHA workflows (some are parked under `_github_disabled/workflows/` to hold the cron until the owner flips them live).

Only remaining work is operator-side, per bot:
1. Apply the SQL migration to the Bot 7 Supabase project.
2. Push the per-bot secrets to the GitHub repo.
3. For bots with a parked `_github_disabled/` folder, `mv _github_disabled/workflows/*.yml .github/workflows/` once creds land.
4. Flip the bot's `*_LIVE` kill-switch (`BOT16_POSTING_LIVE`, `BOT18_UPLOAD_LIVE`, …) to `true`.
