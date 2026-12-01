"""Legal risk classifier.

Hard regex first (cheap, catches 90% of garbage). Groq fallback for the
ambiguous residue when a key is present. Returns a LegalRisk dataclass;
any `blocked=True` terminates scoring for that opportunity.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.scoring.legal")

# Trademark / patented terms + copyrighted character cues.
_TRADEMARKS = (
    r"\b(disney|marvel|pokemon|nintendo|pok[eé]mon|star wars|harry potter|"
    r"mickey mouse|hello kitty|sanrio|lego|supreme|louis vuitton|gucci|"
    r"apple(?:\s)?(?:iphone|airpod|ipad|watch)|nike(?:\s)?(?:air|jordan)|"
    r"adidas(?:\s)?yeezy)\b"
)

# Medical / FDA claims that trigger action against listings.
_MEDICAL = (
    r"\b(cure|treat|diagnose|prevent)(?:s|ing|ed)?\s+"
    r"(cancer|covid|diabetes|arthritis|alzheimer|depression|anxiety|"
    r"acne|erectile|baldness|obesity|hypertension)\b"
)

# Patent-protected product categories (common dropship traps).
_PATENTED = r"\b(airpod|dyson\s+airwrap|theragun|allbirds|yeti|tile\s+tracker)\b"


@dataclass
class LegalRisk:
    blocked: bool
    reasons: list[str]
    confidence: float  # 0..1; 1 = regex certain, <1 = llm uncertain


def legal_risk(title: str, description: str = "") -> LegalRisk:
    text = f"{title}\n{description}".lower()
    reasons: list[str] = []
    if re.search(_TRADEMARKS, text, re.IGNORECASE):
        reasons.append("trademark")
    if re.search(_MEDICAL, text, re.IGNORECASE):
        reasons.append("medical_claim")
    if re.search(_PATENTED, text, re.IGNORECASE):
        reasons.append("patented_product")
    if reasons:
        return LegalRisk(blocked=True, reasons=reasons, confidence=1.0)

    # Ambiguous zone — Groq fallback.
    if is_placeholder(get("GROQ_API_KEY")):
        return LegalRisk(blocked=False, reasons=[], confidence=0.5)

    verdict = _groq_classify(title, description)
    return verdict or LegalRisk(blocked=False, reasons=[], confidence=0.5)


def _groq_classify(title: str, description: str) -> LegalRisk | None:
    try:
        from shared.groq_client import complete_json
    except Exception:  # noqa: BLE001
        return None
    prompt = (
        "Classify this product listing for US/UK/CA/AU/NZ dropshipping legal risk. "
        "Return JSON: {\"blocked\": bool, \"reasons\": [...], \"confidence\": 0..1}. "
        "Block only for: trademark infringement, patent infringement, FDA/medical "
        "claims, counterfeit items, hazardous materials. "
        f"\nTITLE: {title}\nDESCRIPTION: {description[:400]}"
    )
    try:
        out = complete_json(prompt, max_tokens=200) or {}
        return LegalRisk(
            blocked=bool(out.get("blocked")),
            reasons=list(out.get("reasons", [])),
            confidence=float(out.get("confidence", 0.6)),
        )
    except Exception as e:  # noqa: BLE001
        log.warning("groq legal classify failed: %s", e)
        return None
