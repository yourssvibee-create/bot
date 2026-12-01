"""7 digital-product signal sources.

Each returns `list[Opportunity]`. Failures swallowed with a log line.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass, asdict

import httpx

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot3.discovery")

UA = "Mozilla/5.0 ominvo/bot3"


@dataclass
class Opportunity:
    source: str
    external_id: str
    title: str
    category: str | None
    raw: dict
    observed_price: float | None = None
    observed_sales: int | None = None


# ─── 1. Gumroad Discover ────────────────────────────────────────────────
def gumroad_discover(category: str = "software") -> list[Opportunity]:
    try:
        r = httpx.get(
            f"https://gumroad.com/discover/products?category={category}&sort=best_selling",
            headers={"User-Agent": UA}, timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("gumroad discover failed: %s", e)
        return []
    out: list[Opportunity] = []
    # Gumroad embeds a JSON blob in __NEXT_DATA__ on newer pages; fallback to link scrape.
    for m in re.finditer(r'"product_id":"([^"]+)","name":"([^"]+)".*?"formatted_price":"([^"]+)"', r.text):
        pid, name, price = m.group(1), m.group(2), m.group(3)
        try:
            p = float(re.sub(r"[^\d.]", "", price))
        except Exception:  # noqa: BLE001
            p = None
        out.append(Opportunity(
            source="gumroad", external_id=pid, title=name, category=category,
            raw={"price_str": price}, observed_price=p,
        ))
    return out[:30]


# ─── 2. Whop Marketplace ────────────────────────────────────────────────
def whop_marketplace() -> list[Opportunity]:
    try:
        r = httpx.get(
            "https://whop.com/discover/trending/",
            headers={"User-Agent": UA}, timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("whop marketplace failed: %s", e)
        return []
    out: list[Opportunity] = []
    for m in re.finditer(r'"id":"(prod_[^"]+)","title":"([^"]+)"', r.text):
        pid, title = m.group(1), m.group(2)
        out.append(Opportunity(source="whop", external_id=pid, title=title, category=None, raw={}))
    return out[:30]


# ─── 3. Lemon Squeezy Explore ───────────────────────────────────────────
def lemonsqueezy_explore() -> list[Opportunity]:
    try:
        r = httpx.get(
            "https://www.lemonsqueezy.com/discover",
            headers={"User-Agent": UA}, timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("lemonsqueezy explore failed: %s", e)
        return []
    out: list[Opportunity] = []
    for m in re.finditer(r'href="/([^/"]+)/([^/"]+)"[^>]*>\s*<[^>]+>\s*([^<]{6,80})</', r.text):
        store, slug, title = m.group(1), m.group(2), m.group(3).strip()
        out.append(Opportunity(
            source="lemonsqueezy", external_id=f"{store}/{slug}", title=title[:120],
            category=None, raw={"store": store, "slug": slug},
        ))
    return out[:30]


# ─── 4. Etsy digital section ────────────────────────────────────────────
def etsy_digital(query: str = "notion template") -> list[Opportunity]:
    try:
        r = httpx.get(
            f"https://www.etsy.com/search?q={query}&explicit=1&is_digital=true",
            headers={"User-Agent": UA}, timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("etsy digital failed: %s", e)
        return []
    out: list[Opportunity] = []
    for m in re.finditer(r'data-listing-id="(\d+)"[^>]*>.*?<h3[^>]*>\s*([^<]{6,120})</h3>', r.text, re.DOTALL):
        lid, title = m.group(1), m.group(2).strip()
        out.append(Opportunity(source="etsy", external_id=lid, title=title, category=query, raw={}))
    return out[:30]


# ─── 5. Envato trending ─────────────────────────────────────────────────
def envato_trending(category: str = "graphicriver") -> list[Opportunity]:
    try:
        r = httpx.get(
            f"https://{category}.net/popular",
            headers={"User-Agent": UA}, timeout=15,
        )
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("envato %s failed: %s", category, e)
        return []
    out: list[Opportunity] = []
    for m in re.finditer(r'href="/item/[^"]+/(\d+)"[^>]*>\s*([^<]{6,120})<', r.text):
        iid, title = m.group(1), m.group(2).strip()
        out.append(Opportunity(source="envato", external_id=iid, title=title, category=category, raw={}))
    return out[:30]


# ─── 6. Product Hunt ───────────────────────────────────────────────────
def producthunt() -> list[Opportunity]:
    try:
        r = httpx.get("https://www.producthunt.com/", headers={"User-Agent": UA}, timeout=15)
        if r.status_code != 200:
            return []
    except Exception as e:  # noqa: BLE001
        log.warning("producthunt failed: %s", e)
        return []
    out: list[Opportunity] = []
    m = re.search(r'<script id="__NEXT_DATA__"[^>]*>(\{.+?\})</script>', r.text, re.DOTALL)
    if m:
        try:
            data = json.loads(m.group(1))
        except Exception:  # noqa: BLE001
            data = {}
        for hit in _walk_dicts(data, "tagline"):
            name = hit.get("name") or hit.get("slug") or ""
            pid = str(hit.get("id") or hit.get("slug") or name)
            if name:
                out.append(Opportunity(source="producthunt", external_id=pid, title=name[:120], category=None, raw=hit))
    return out[:30]


def _walk_dicts(obj, key):
    hits = []
    if isinstance(obj, dict):
        if key in obj:
            hits.append(obj)
        for v in obj.values():
            hits.extend(_walk_dicts(v, key))
    elif isinstance(obj, list):
        for v in obj:
            hits.extend(_walk_dicts(v, key))
    return hits


# ─── 7. Reddit ──────────────────────────────────────────────────────────
def reddit_digital() -> list[Opportunity]:
    out: list[Opportunity] = []
    for sr in ("Entrepreneur", "SideProject", "Notion", "DigitalMarketing"):
        try:
            r = httpx.get(
                f"https://www.reddit.com/r/{sr}/top.json",
                params={"t": "week", "limit": 20},
                headers={"User-Agent": "ominvo/bot3"},
                timeout=10,
            )
            for p in r.json().get("data", {}).get("children", []):
                d = p.get("data", {})
                out.append(Opportunity(
                    source="reddit", external_id=d["id"], title=d.get("title", "")[:120],
                    category=sr, raw={"ups": d.get("ups"), "subreddit": sr, "url": d.get("url")},
                ))
        except Exception as e:  # noqa: BLE001
            log.warning("reddit %s failed: %s", sr, e)
    return out


def scrape_all() -> list[Opportunity]:
    out: list[Opportunity] = []
    for cat in ("software", "design", "business-and-money", "self-improvement"):
        out.extend(gumroad_discover(cat))
    out.extend(whop_marketplace())
    out.extend(lemonsqueezy_explore())
    for q in ("notion template", "ai prompt pack", "ui kit", "canva template"):
        out.extend(etsy_digital(q))
    out.extend(envato_trending())
    out.extend(producthunt())
    out.extend(reddit_digital())
    log.info("discovery total=%d", len(out))
    return out
