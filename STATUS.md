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
- 🟡 bot10-etsy-pod
- 🟡 bot11-fiverr
- 🟡 bot12-tiktok-shop
- 🟡 bot13-stock-photo
- 🟡 bot14-gta-maps
- 🟡 bot15-twitch-analytics
- 🟡 bot16-music-sfx
- 🟡 bot17-drop-service

> 2026-12-03 swap: bot10-pseo, bot11-free-tools, bot12-ai-api killed from queue; replaced with bot14/19/20.
> 2026-12-05 renumber: bots renumbered to contiguous serial. bot13→10, bot14→11, bot16→12, bot17→13, bot18→14, bot19→15, bot20→16. Historical killed codenames (old bot10-pseo / bot11-free-tools / bot12-ai-api) are gone from the live tree.
> Final stack: 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17 = 17 bots + 3 sidecars.
> 2026-12-05 scaffold: bot17-drop-service (Video Editing + AI UGC retainers; freelancer-delivered via Upwork + Wise/Payoneer). Smoke test green (5 pass / 5 skip placeholder-gated).

## What "🟡 scaffold complete" means

Every 🟡 bot ships: `pyproject.toml`, `src/{config,llm,notify,approval_handler,orchestrator}.py`, per-feature sub-packages, SQL migration under `sql/`, Telegram approval callbacks, and GHA workflows (some are parked under `_github_disabled/workflows/` to hold the cron until the owner flips them live).

Only remaining work is operator-side, per bot:
1. Apply the SQL migration to the Bot 7 Supabase project.
2. Push the per-bot secrets to the GitHub repo.
3. For bots with a parked `_github_disabled/` folder, `mv _github_disabled/workflows/*.yml .github/workflows/` once creds land.
4. Flip the bot's `*_LIVE` kill-switch (`BOT12_POSTING_LIVE`, `BOT14_UPLOAD_LIVE`, …) to `true`.
