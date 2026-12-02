# Bot 9 — Newsletter + Backlink Farm

Writes each newsletter once; publishes to Beehiiv + `blog.ominvo.com` + 9 republish platforms with a canonical tag pointing back to ominvo.com.

**Cadence:** 3 editions/week (Mon/Wed/Fri). **Target:** ~1,500 DA-85-100 backlinks/year.

## Guardrails
- `BOT9_PUBLISH_LIVE=false` by default. Publisher raises `PermissionError` unless env true **and** a Telegram approval tap has been recorded.
- Every republish has `rel="canonical"` set to `ominvo.com/<slug>` — hard-enforced in `publisher.py`.
- 2–3 inline Ominvo product links + author bio appended to every republish.
- SimHash topic-dedup within `BOT9_TOPIC_DEDUP_DAYS` (default 60).
- 11-platform fanout staggered over ~2 hours (`BOT9_PLATFORM_STAGGER_MIN`).

## Layout (to be built)
```
src/
  config.py              # ✅ require_bot_id({"bot9"}) guard
  orchestrator.py        # 9-step pipeline per edition
  topics/                # queue + ranker + SimHash dedup
  writer/                # LLM pool newsletter writer + per-platform rewriter
  assets/                # Flux featured + inline graphics
  publishers/
    beehiiv.py           # primary
    blog.py              # git commit → Vercel
    medium.py
    wordpress.py
    blogger.py
    devto.py
    hashnode.py
    notion.py
    tumblr.py
    mirror.py
    linkedin_articles.py # Playwright
    substack.py          # Playwright
  enforce/
    canonical.py         # hard-gate before any publish
    inline_links.py
    bio.py
  repurpose/             # handoff to Bot 2 + Bot 5 queues
  backlinks/             # Firecrawl poller → bot9_backlinks
sql/
  001_bot9_schema.sql    # 5 tables
tests/
```

## Build status (started 2026-12-02)
- [x] 1. Scaffold + `require_bot_id` guard
- [ ] 2. Next.js blog template + Vercel deploy
- [ ] 3. Supabase migration (5 tables)
- [ ] 4. Topic queue + ranker
- [ ] 5. Newsletter writer + per-platform rewriter
- [ ] 6. Beehiiv publisher
- [ ] 7. Blog publisher (git → Vercel)
- [ ] 8. 8 API publishers
- [ ] 9. 2 Playwright publishers (LinkedIn Articles + Substack)
- [ ] 10. Canonical + bio + inline-link enforcer
- [ ] 11. Social repurpose dispatcher
- [ ] 12. Backlink poller
- [ ] 13. GHA workflow + smoke tests
