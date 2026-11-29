"""shared/research — 5-tier market intelligence used by Bot 14's
assurance gate. Each source's module exposes a thin `fetch(query)` that
returns a dict and is safe to call behind `cache.get_or_fetch()`.

Sources (free / public / already-paid APIs only):
  - fiverr_scraper         (Firecrawl)
  - upwork_scraper         (Firecrawl)
  - meta_ad_library        (Meta Graph API, free FB dev app)
  - tiktok_creative        (Firecrawl)
  - google_ads_transparency(Firecrawl)
  - google_trends          (pytrends)
  - exploding_topics       (Firecrawl)
  - reddit_pain_miner      (PRAW)
  - competitor_analyzer    (derived, uses fiverr_scraper)
"""
