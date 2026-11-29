"""pytrends wrapper: 90-day trend direction per term. Free, unofficial."""
from __future__ import annotations

from typing import Any

from ..logging import get_logger
from .cache import get_or_fetch

log = get_logger("research.gtrends")


def trend_90d(term: str) -> dict[str, Any]:
    def _fetch() -> dict[str, Any]:
        try:
            from pytrends.request import TrendReq  # type: ignore
        except ImportError:
            log.info("pytrends.not_installed")
            return {"term": term, "direction": "flat", "slope": 0.0, "note": "pytrends_missing"}
        try:
            pt = TrendReq(hl="en-US", tz=0, retries=2, timeout=(5, 20))
            pt.build_payload([term], cat=0, timeframe="today 3-m", geo="", gprop="")
            df = pt.interest_over_time()
            if df is None or df.empty:
                return {"term": term, "direction": "flat", "slope": 0.0}
            values = df[term].tolist()
            # Simple slope: avg of last 3 weeks vs first 3.
            if len(values) < 6:
                return {"term": term, "direction": "flat", "slope": 0.0}
            head = sum(values[:3]) / 3.0
            tail = sum(values[-3:]) / 3.0
            slope = tail - head
            direction = "rising" if slope > 5 else "declining" if slope < -5 else "flat"
            return {"term": term, "direction": direction, "slope": slope}
        except Exception as e:
            log.warning("pytrends.fetch_failed term=%s err=%s", term, e)
            return {"term": term, "direction": "flat", "slope": 0.0, "error": str(e)}

    return get_or_fetch("google_trends", f"term90d:{term}", _fetch)
