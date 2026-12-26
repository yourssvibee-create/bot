# shared/social

Shared social-media pool. Mirror of `shared/llm/` for TikTok, Meta
(Facebook + Instagram), Pinterest, LinkedIn, YouTube, X, and Reddit.

## Use

```python
from shared.social import tiktok, meta, pinterest, linkedin, youtube, x, reddit

res = tiktok.post(
    bot_id="bot2",
    video_url="https://cdn.ominvo.com/videos/clip_123.mp4",
    caption="…",
    privacy_level="PUBLIC_TO_EVERYONE",
    is_ai_generated=True,
)

meta.post_to_ig(bot_id="bot2", image_url="…", caption="…")
meta.post_to_fb(bot_id="bot2", message="…", link="…")

pinterest.create_pin(
    bot_id="bot13",
    board_id="…",
    image_url="…",
    title="…", description="…",
    link="https://etsy.com/listing/…",
)

linkedin.post(bot_id="bot2", text="…")
youtube.post(bot_id="bot2", video_path="/tmp/x.mp4", title="…")
x.post(bot_id="bot2", text="…")
reddit.post(bot_id="bot1", subreddit="ominvo", title="…", text="…")
```

Each call:
1. Reads shared app secrets from env (loaded from `/.env.pool`).
2. Reads per-bot account creds from env (loaded from `/bot{N}/.env`).
3. Checks local rate limits (`shared.social.state`) and circuit breaker.
4. Calls the platform API.
5. Logs the attempt to `social_post_log` and bumps `social_account_registry`.

Returns a `PostResult` (never raises on operational failures — check
`result.success`).

## Credential split

**Shared (`/.env.pool`):** everything a developer app is issued once.
- `TIKTOK_CLIENT_KEY`, `TIKTOK_CLIENT_SECRET`
- `META_APP_ID`, `META_APP_SECRET`
- `PINTEREST_APP_ID`, `PINTEREST_APP_SECRET`
- `LINKEDIN_CLIENT_ID`, `LINKEDIN_CLIENT_SECRET`
- `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`
- `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET`

**X / Twitter:** browser automation only (API path removed Dec 18 — cost decision). `shared.social.x.post()` raises `SocialError(code="x_api_disabled")`; posting bots must use their Playwright adapter.

**Per-bot (`/bot{N}/.env`):** everything that identifies the account.
- `*_ACCESS_TOKEN`, `*_REFRESH_TOKEN`, `*_ACCESS_SECRET`
- `*_OPEN_ID`, `*_PAGE_ID`, `*_PAGE_ACCESS_TOKEN`
- `*_MEMBER_URN`, `*_CHANNEL_ID`, `*_IG_BUSINESS_ACCOUNT_ID`
- `*_USERNAME`, `*_PASSWORD`, `*_EMAIL`
- `*_BOARD_ID`, `*_BOARD_MAP`, `*_USER_AGENT`

Resolution order per account key:
1. `BOT{N}_{PLATFORM}_{KEY}` (explicit prefix)
2. `{PLATFORM}_{KEY}` (plain, from the bot's own loaded .env)

## Tables

See `shared/sql/005_social_pool.sql`.

- `social_post_log` — every post attempt, success or not.
- `social_token_rotations` — every refresh attempt.
- `social_account_registry` — one row per (bot_id, platform), carries
  `current_expires_at` and daily post counters.

## Nightly health check

`scripts/social_token_health_nightly.py` runs at 03:30 UTC via
`.github/workflows/social-token-health.yml`:

1. Pulls accounts with `current_expires_at < now() + 7 days`.
2. Calls the matching refresher from `token_refresh/`.
3. Logs each rotation and emits a Telegram alert on failure.
4. Writes `reports/social_health_YYYY-MM-DD.md`.
