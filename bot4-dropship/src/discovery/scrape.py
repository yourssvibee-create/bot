"""8 opportunity signal sources.

Each returns `list[Opportunity]`. Failures swallowed with a log line —
discovery must never hard-fail the pipeline. Firecrawl-backed scrapes
use `shared.research.firecrawl_client` when `FIRECRAWL_API_KEY` is set.
"""
from __future__ import annotations

import json
from dataclasses import dataclass, asdict
from typing import Any

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.discovery")

MARKETS = ("US", "CA", "UK", "AU", "NZ")


@dataclass
class Opportunity:
    source: str
    external_id: str
    title: str
    raw: dict
    market: str | None = None
    ad_running_days: int | None = None
    supplier_cost: float | None = None
    retail_price: float | None = None

    def to_row(self) -> dict:
        d = asdict(self)
        d["raw"] = json.dumps(self.raw)
        return d


# ─── 1. TikTok Creative Center ──────────────────────────────────────────
def tiktok_cc(market: str = "US", limit: int = 20) -> list[Opportunity]:
    try:
        # TikTok CC public JSON — endpoint shape varies; wrap defensively.
        r = httpx.get(
            "https://ads.tiktok.com/business/creativecenter/inspiration/popular/hashtag/pc/en",
            params={"period": "30", "country_code": market, "limit": limit},
            headers={"User-Agent": "Mozilla/5.0 ominvo/bot4"},
            timeout=15,
        )
        if r.status_code != 200:
            return []
        return _parse_tiktok(r.text, market)
    except Exception as e:  # noqa: BLE001
        log.warning("tiktok_cc(%s) failed: %s", market, e)
        return []


def _parse_tiktok(html: str, market: str) -> list[Opportunity]:
    # TikTok CC is React-rendered; heuristic parse of embedded JSON.
    import re

    m = re.search(r'window\.__INITIAL_STATE__\s*=\s*(\{.+?\});', html, re.DOTALL)
    if not m:
        return []
    try:
        state = json.loads(m.group(1))
    except Exception:  # noqa: BLE001
        return []
    out: list[Opportunity] = []
    for hit in _walk_dicts(state, "hashtag_name"):
        out.append(Opportunity(
            source="tiktok_cc", external_id=str(hit.get("hashtag_id", hit["hashtag_name"])),
            title=hit["hashtag_name"], raw=hit, market=market,
        ))
    return out[:20]


def _walk_dicts(obj: Any, key: str) -> list[dict]:
    hits: list[dict] = []
    if isinstance(obj, dict):
        if key in obj:
            hits.append(obj)
        for v in obj.values():
            hits.extend(_walk_dicts(v, key))
    elif isinstance(obj, list):
        for v in obj:
            hits.extend(_walk_dicts(v, key))
    return hits


# ─── 2. Meta (Facebook) Ad Library ──────────────────────────────────────
def meta_ad_library(market: str = "US", query: str = "product", limit: int = 20) -> list[Opportunity]:
    token = get("BOT11_META_APP_TOKEN")
    if is_placeholder(token):
        return []
    try:
        r = httpx.get(
            "https://graph.facebook.com/v18.0/ads_archive",
            params={
                "access_token": token, "search_terms": query, "ad_type": "ALL",
                "ad_reached_countries": f"['{market}']", "limit": limit,
                "fields": "id,ad_creation_time,page_name,ad_creative_bodies,ad_delivery_start_time,ad_delivery_stop_time",
            },
            timeout=20,
        )
        if r.status_code != 200:
            log.warning("meta ad_library %s: %s", r.status_code, r.text[:200])
            return []
        data = r.json().get("data", [])
    except Exception as e:  # noqa: BLE001
        log.warning("meta ad_library failed: %s", e)
        return []
    out: list[Opportunity] = []
    for a in data:
        start = a.get("ad_delivery_start_time")
        days = None
        if start:
            from datetime import datetime, timezone
            try:
                days = (datetime.now(timezone.utc) - datetime.fromisoformat(start.replace("Z", "+00:00"))).days
            except Exception:  # noqa: BLE001
                pass
        title = (a.get("ad_creative_bodies") or [a.get("page_name", "")])[0][:120]
        out.append(Opportunity(
            source="meta_ads", external_id=str(a["id"]), title=title,
            raw=a, market=market, ad_running_days=days,
        ))
    return out


# ─── 3. AliExpress Dropshipping Center ──────────────────────────────────
def aliexpress_dsc(market: str = "US") -> list[Opportunity]:
    try:
        r = httpx.get(
            "https://aliexpress.com/w/wholesale-trending.html",
            headers={"User-Agent": "Mozilla/5.0 ominvo/bot4"},
            timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("aliexpress_dsc failed: %s", e)
        return []
    import re
    matches = re.findall(r'"productId":"(\d+)","title":"([^"]+)"', r.text)
    return [
        Opportunity(source="aliexpress_dsc", external_id=pid, title=title, raw={"id": pid}, market=market)
        for pid, title in matches[:20]
    ]


# ─── 4. CJ Winning Products ─────────────────────────────────────────────
def cj_winners() -> list[Opportunity]:
    from src import config as _cfg
    if not _cfg.has_cj():
        return []
    try:
        r = httpx.get(
            "https://developers.cjdropshipping.com/api2.0/v1/product/list",
            params={"pageNum": 1, "pageSize": 20, "sortType": "HOT"},
            headers={"CJ-Access-Token": get("BOT4_CJ_API_KEY") or ""},
            timeout=20,
        )
        data = r.json().get("data", {}).get("list", []) if r.status_code == 200 else []
    except Exception as e:  # noqa: BLE001
        log.warning("cj_winners failed: %s", e)
        return []
    return [
        Opportunity(source="cj_winners", external_id=str(p["pid"]), title=p.get("productNameEn", ""), raw=p,
                    supplier_cost=float(p.get("sellPrice", 0) or 0))
        for p in data
    ]


# ─── 5. Amazon Movers & Shakers ─────────────────────────────────────────
def amazon_movers() -> list[Opportunity]:
    try:
        r = httpx.get(
            "https://www.amazon.com/gp/movers-and-shakers",
            headers={"User-Agent": "Mozilla/5.0 ominvo/bot4"},
            timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("amazon_movers failed: %s", e)
        return []
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(r.text, "html.parser")
    out: list[Opportunity] = []
    for item in soup.select("[data-asin]")[:20]:
        asin = item.get("data-asin")
        title = item.get_text(" ", strip=True)[:120]
        if asin and title:
            out.append(Opportunity(source="amazon_movers", external_id=asin, title=title, raw={"asin": asin}, market="US"))
    return out


# ─── 6. TikTok Shop bestsellers ─────────────────────────────────────────
def tiktok_shop(market: str = "US") -> list[Opportunity]:
    try:
        r = httpx.get(
            f"https://www.tiktok.com/shop/discover?region={market}",
            headers={"User-Agent": "Mozilla/5.0 ominvo/bot4"},
            timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("tiktok_shop failed: %s", e)
        return []
    import re
    matches = re.findall(r'"product_id":"(\d+)","title":"([^"]+)"', r.text)
    return [
        Opportunity(source="tt_shop", external_id=pid, title=title, raw={"id": pid}, market=market)
        for pid, title in matches[:20]
    ]


# ─── 7. Reddit ───────────────────────────────────────────────────────────
def reddit_winners() -> list[Opportunity]:
    out: list[Opportunity] = []
    for sr in ("shutupandtakemymoney", "dropship"):
        try:
            r = httpx.get(
                f"https://www.reddit.com/r/{sr}/top.json",
                params={"t": "week", "limit": 25},
                headers={"User-Agent": "ominvo/bot4"},
                timeout=10,
            )
            for p in r.json().get("data", {}).get("children", []):
                d = p.get("data", {})
                out.append(Opportunity(
                    source="reddit", external_id=d["id"], title=d.get("title", "")[:120],
                    raw={"ups": d.get("ups"), "subreddit": sr, "url": d.get("url")},
                ))
        except Exception as e:  # noqa: BLE001
            log.warning("reddit %s failed: %s", sr, e)
    return out


# ─── 8. Google Trends ───────────────────────────────────────────────────
def pytrends_rising(seeds: list[str]) -> list[Opportunity]:
    try:
        from pytrends.request import TrendReq
    except Exception as e:  # noqa: BLE001
        log.warning("pytrends unavailable: %s", e)
        return []
    pt = TrendReq(hl="en-US", tz=0)
    out: list[Opportunity] = []
    for seed in seeds:
        try:
            pt.build_payload([seed], timeframe="today 12-m", geo="")
            df = pt.related_queries().get(seed, {}).get("rising")
            if df is None or df.empty:
                continue
            for _, row in df.iterrows():
                out.append(Opportunity(
                    source="pytrends", external_id=f"{seed}:{row['query']}",
                    title=str(row["query"]), raw={"value": int(row["value"]), "seed": seed},
                ))
        except Exception as e:  # noqa: BLE001
            log.warning("pytrends(%s) failed: %s", seed, e)
    return out


# ─── Composite ──────────────────────────────────────────────────────────
def scrape_all(seeds: list[str] | None = None) -> list[Opportunity]:
    seeds = seeds or ["gadget", "kitchen gadget", "home decor", "beauty", "fitness"]
    out: list[Opportunity] = []
    for m in MARKETS:
        out.extend(tiktok_cc(m))
        out.extend(tiktok_shop(m))
    out.extend(meta_ad_library("US", "trending"))
    out.extend(aliexpress_dsc())
    out.extend(cj_winners())
    out.extend(amazon_movers())
    out.extend(reddit_winners())
    out.extend(pytrends_rising(seeds))
    log.info("discovery total opportunities=%d", len(out))
    return out
