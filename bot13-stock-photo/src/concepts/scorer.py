"""Groq-scored concept ranker + Supabase enqueue.

The scorer asks the LLM to produce 5 subscores for one concept:
  demand, saturation, safety, lucrative, flux_fit (each 0–100).
These combine with weights from config.SCORE_WEIGHTS → total_score.
Rows below a cutoff are inserted with status='rejected' (low_score) for
the audit trail; rows above go in as status='queued' for Telegram tap.
"""
from __future__ import annotations

import json

from shared.db import execute, fetch_one
from shared.llm import score_json
from shared.logging import get_logger
from shared.resilience.content_varier import simhash

from src.config import SCORE_WEIGHTS
from .scraper import ConceptCandidate

log = get_logger("bot13.concepts.scorer")

_CUTOFF_TOTAL = 55.0   # anything below is auto-rejected


_PROMPT = """You are a stock-photography market analyst. Score this image
concept on 5 axes, each 0–100 integer. Output strict JSON only.

Concept: {title}
Category: {category}
Source signal: {source}

Axes:
- demand: how often buyers search this right now (100 = top-10 trending)
- saturation: how crowded the market is (100 = oversaturated; LOWER IS BETTER)
- safety: commercial safety — no recognizable people, brand logos, or copyrighted
  characters required (100 = fully abstract / inanimate)
- lucrative: expected royalty value — enterprise business/lifestyle > abstract
- flux_fit: how well Flux can render this without model-release problems
  (portraits, named people, hands, text-heavy signage = LOW)

JSON schema:
{{"demand": int, "saturation": int, "safety": int, "lucrative": int, "flux_fit": int, "notes": "..."}}"""


def score_concept(c: ConceptCandidate) -> dict:
    """Returns dict with the 5 subscores + total_score + notes."""
    try:
        raw = score_json(
            _PROMPT.format(title=c.title, category=c.category, source=c.source),
            schema_hint={"demand": "int", "saturation": "int", "safety": "int",
                         "lucrative": "int", "flux_fit": "int", "notes": "str"},
        )
    except Exception as e:
        log.warning("bot13.scorer.llm_fail", extra={"slug": c.slug, "err": str(e)})
        return {"demand": 40, "saturation": 60, "safety": 60, "lucrative": 40,
                "flux_fit": 50, "notes": f"llm_fail:{e}", "total_score": 0.0}

    sub = {k: float(raw.get(k, 0) or 0) for k in ("demand", "saturation", "safety", "lucrative", "flux_fit")}
    total = (
        sub["demand"]     * SCORE_WEIGHTS["demand"]
        + sub["saturation"] * SCORE_WEIGHTS["saturation"]
        + sub["safety"]    * SCORE_WEIGHTS["safety"]
        + sub["lucrative"] * SCORE_WEIGHTS["lucrative"]
        + sub["flux_fit"]  * SCORE_WEIGHTS["flux_fit"]
    )
    # Normalize to 0–100 (max possible given weights sum to 0.60).
    total = total / 0.60 if total > 0 else 0.0
    sub["notes"] = str(raw.get("notes", ""))[:400]
    sub["total_score"] = round(total, 2)
    return sub


def enqueue(c: ConceptCandidate, subscores: dict) -> int | None:
    """Insert one scored concept. Returns row id, or None on dupe/rejection."""
    sh = simhash(f"{c.title} {c.category} {' '.join(c.seed_keywords)}")

    # Light SimHash dedup — within last 90 days, any row with exact match is skipped.
    dup = fetch_one(
        "SELECT id FROM bot13_concepts "
        "WHERE simhash=%s AND created_at > now() - INTERVAL '90 days' LIMIT 1",
        (sh,),
    )
    if dup:
        log.info("bot13.concepts.dedup_hit", extra={"slug": c.slug, "existing": dup["id"]})
        return None

    status = "queued" if subscores["total_score"] >= _CUTOFF_TOTAL else "rejected"
    rejected_reason = None if status == "queued" else "low_score"

    row = fetch_one(
        """
        INSERT INTO bot13_concepts
          (slug, title, category, seed_keywords, source,
           demand_score, saturation, safety_score, lucrative_score, flux_fit_score,
           total_score, simhash, status, rejected_reason)
        VALUES (%s,%s,%s,%s,%s, %s,%s,%s,%s,%s, %s,%s,%s,%s)
        ON CONFLICT (slug) DO NOTHING
        RETURNING id
        """,
        (
            c.slug, c.title, c.category, c.seed_keywords, c.source,
            subscores["demand"], subscores["saturation"], subscores["safety"],
            subscores["lucrative"], subscores["flux_fit"],
            subscores["total_score"], sh, status, rejected_reason,
        ),
    )
    if not row:
        return None

    cid = int(row["id"])
    if status == "rejected":
        execute(
            "INSERT INTO bot13_rejected (ref_kind, ref_id, reason, payload) VALUES ('concept', %s, 'low_score', %s)",
            (cid, json.dumps({"subscores": subscores, "title": c.title})),
        )
    return cid
