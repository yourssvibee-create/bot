"""Free HTTP proxy pool, refreshed on cron, health-checked, Supabase-backed.

Sources (free, GitHub-hosted, no API key):
  - proxyscrape    : https://cdn.jsdelivr.net/gh/proxyscrape/free-proxy-list@main/proxies/all/data.txt
  - databay        : https://raw.githubusercontent.com/databay-labs/free-proxy-list/master/http.txt
  - vadim287       : https://raw.githubusercontent.com/Vadim287/free-proxy/main/data/http.txt

Health check: HTTPS GET to https://api.ipify.org through the proxy with a
3s timeout. Proxies that fail `BOT14_PROXY_FAILURE_THRESHOLD` (default 3)
consecutive checks go `is_alive=false`; we retry them after 24h.

Table: bot14_proxies.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Optional

import httpx

from ..config import get_int
from ..db import execute, fetch_all, fetch_one, tx
from ..logging import get_logger

log = get_logger("resilience.proxy_pool")

SOURCES: dict[str, str] = {
    "proxyscrape": "https://cdn.jsdelivr.net/gh/proxyscrape/free-proxy-list@main/proxies/all/data.txt",
    "databay":     "https://raw.githubusercontent.com/databay-labs/free-proxy-list/master/http.txt",
    "vadim287":    "https://raw.githubusercontent.com/Vadim287/free-proxy/main/data/http.txt",
}

HEALTH_URL = "https://api.ipify.org?format=text"
HEALTH_TIMEOUT_S = 3.0


@dataclass
class Proxy:
    proxy_url: str
    proxy_type: str = "http"
    source: str = "proxyscrape"
    country: Optional[str] = None


def _parse_list(text: str, *, source: str) -> list[Proxy]:
    out: list[Proxy] = []
    for line in text.splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        # Accept "host:port" or "scheme://host:port".
        url = s if "://" in s else f"http://{s}"
        out.append(Proxy(proxy_url=url, source=source))
    return out


def fetch_all_sources(client: Optional[httpx.Client] = None) -> list[Proxy]:
    close = client is None
    c = client or httpx.Client(timeout=15, follow_redirects=True)
    try:
        acc: list[Proxy] = []
        for name, url in SOURCES.items():
            try:
                r = c.get(url)
                r.raise_for_status()
                parsed = _parse_list(r.text, source=name)
                acc.extend(parsed)
                log.info("proxy.source.fetched source=%s count=%d", name, len(parsed))
            except Exception as e:
                log.warning("proxy.source.failed source=%s err=%s", name, e)
        return acc
    finally:
        if close:
            c.close()


def health_check(proxy_url: str) -> bool:
    """Return True if the proxy returns our IP within HEALTH_TIMEOUT_S."""
    try:
        with httpx.Client(
            proxies={"http://": proxy_url, "https://": proxy_url},
            timeout=HEALTH_TIMEOUT_S,
        ) as c:
            r = c.get(HEALTH_URL)
            return r.status_code == 200 and len(r.text.strip()) > 0
    except Exception:
        return False


def refresh(limit_check: int = 300) -> dict[str, int]:
    """Pull fresh lists, upsert into bot14_proxies, health-check up to
    `limit_check` currently-alive rows. Returns {fetched, alive, dead}."""
    fetched = fetch_all_sources()
    now = datetime.now(timezone.utc)
    with tx() as conn:
        for p in fetched:
            conn.execute(
                """
                INSERT INTO bot14_proxies
                    (proxy_url, proxy_type, source, country, last_checked, is_alive, failure_count)
                VALUES (%s, %s, %s, %s, %s, true, 0)
                ON CONFLICT (proxy_url) DO UPDATE SET
                    source = EXCLUDED.source,
                    last_checked = EXCLUDED.last_checked
                """,
                (p.proxy_url, p.proxy_type, p.source, p.country, now),
            )

    alive = dead = 0
    rows = fetch_all(
        "SELECT proxy_url, failure_count FROM bot14_proxies WHERE is_alive = true LIMIT %s",
        (limit_check,),
    )
    for row in rows:
        ok = health_check(row["proxy_url"])
        if ok:
            execute(
                "UPDATE bot14_proxies SET failure_count=0, last_checked=NOW() WHERE proxy_url=%s",
                (row["proxy_url"],),
            )
            alive += 1
        else:
            on_failure(row["proxy_url"])
            dead += 1
    log.info("proxy.refresh fetched=%d alive=%d dead=%d", len(fetched), alive, dead)
    return {"fetched": len(fetched), "alive": alive, "dead": dead}


def get_proxy(country: Optional[str] = None, assigned_to: Optional[str] = None) -> Optional[str]:
    """Return a live proxy URL. Preference order: pinned-to-account > matching country > random alive."""
    if assigned_to:
        row = fetch_one(
            "SELECT proxy_url FROM bot14_proxies WHERE is_alive=true AND assigned_to_account_id=%s LIMIT 1",
            (assigned_to,),
        )
        if row:
            return row["proxy_url"]
    if country:
        row = fetch_one(
            "SELECT proxy_url FROM bot14_proxies WHERE is_alive=true AND country=%s ORDER BY last_checked DESC LIMIT 1",
            (country,),
        )
        if row:
            return row["proxy_url"]
    row = fetch_one(
        "SELECT proxy_url FROM bot14_proxies WHERE is_alive=true ORDER BY RANDOM() LIMIT 1"
    )
    return row["proxy_url"] if row else None


def on_failure(proxy_url: str) -> None:
    """Increment failure_count; mark dead past the threshold."""
    threshold = get_int("BOT14_PROXY_FAILURE_THRESHOLD", 3)
    execute(
        """
        UPDATE bot14_proxies
        SET failure_count = failure_count + 1,
            last_checked = NOW(),
            is_alive = CASE WHEN failure_count + 1 >= %s THEN false ELSE is_alive END
        WHERE proxy_url = %s
        """,
        (threshold, proxy_url),
    )


def revive_old_dead(after_hours: int = 24) -> int:
    """Re-enable proxies marked dead > `after_hours` ago so they get rechecked."""
    cutoff = datetime.now(timezone.utc) - timedelta(hours=after_hours)
    with tx() as conn:
        cur = conn.execute(
            """
            UPDATE bot14_proxies
            SET is_alive = true, failure_count = 0
            WHERE is_alive = false AND last_checked < %s
            RETURNING id
            """,
            (cutoff,),
        )
        return len(cur.fetchall())


def get_alive_count() -> int:
    row = fetch_one("SELECT COUNT(*) AS n FROM bot14_proxies WHERE is_alive = true")
    return int(row["n"]) if row else 0
