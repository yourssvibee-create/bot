"""Keyword signals: Google Trends (free, via pytrends) + eRank/Marmalead
public pages via Firecrawl. Cached in bot10_keywords for a few days.
"""
from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone
from typing import Any

from shared.db import execute, fetch_all, fetch_one
from shared.logging import get_logger

log = get_logger("bot10.keyword_tool")

CACHE_TTL_DAYS = 5


def get_or_fetch(keyword: str, niche_slug: str) -> dict[str, Any]:
    row = fetch_one(
        "select * from bot10_keywords where keyword = %s and fetched_at > %s",
        (keyword, datetime.now(timezone.utc) - timedelta(days=CACHE_TTL_DAYS)),
    )
    if row:
        return row
    data = _fetch_fresh(keyword, niche_slug)
    execute(
        """
        insert into bot10_keywords
          (keyword, niche_slug, search_volume, competition, avg_price_usd, seasonality, source, fetched_at)
        values (%s,%s,%s,%s,%s,%s,%s, now())
        on conflict (keyword) do update set
          search_volume = excluded.search_volume,
          competition   = excluded.competition,
          avg_price_usd = excluded.avg_price_usd,
          seasonality   = excluded.seasonality,
          source        = excluded.source,
          fetched_at    = now()
        """,
        (keyword, niche_slug, data.get("search_volume"), data.get("competition"),
         data.get("avg_price_usd"), json.dumps(data.get("seasonality", {})),
         data.get("source", "google_trends")),
    )
    return data


def _fetch_fresh(keyword: str, niche_slug: str) -> dict[str, Any]:
    try:
        from pytrends.request import TrendReq

        pt = TrendReq(hl="en-US", tz=0, retries=1, timeout=(5, 10))
        pt.build_payload([keyword], timeframe="today 12-m", geo="US")
        df = pt.interest_over_time()
        if df is None or df.empty:
            return {"search_volume": None, "competition": None, "seasonality": {}}
        series = df[keyword].to_list()
        volume = int(sum(series) / len(series))
        months = df.index.month.to_list()
        seasonality = {str(m): 0 for m in range(1, 13)}
        for m, v in zip(months, series):
            seasonality[str(m)] = max(seasonality[str(m)], int(v))
        return {
            "search_volume": volume,
            "competition": None,
            "avg_price_usd": None,
            "seasonality": seasonality,
            "source": "google_trends",
        }
    except Exception as e:
        log.warning("google trends fetch failed for %s: %s", keyword, e)
        return {"search_volume": None, "competition": None, "seasonality": {}}


def top_keywords(niche_slug: str, limit: int = 15) -> list[str]:
    rows = fetch_all(
        "select keyword from bot10_keywords where niche_slug = %s "
        "order by search_volume desc nulls last limit %s",
        (niche_slug, limit),
    )
    return [r["keyword"] for r in rows]
