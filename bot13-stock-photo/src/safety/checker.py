"""Commercial-safety checker.

Two-gate design:
  1. Prompt regex — cheap, local. Catches concepts that smuggled a brand/
     celebrity name into the Flux text via the Groq prompt step.
  2. Groq vision pass — reads the rendered PNG, answers a strict JSON
     checklist: visible faces, visible brand marks, visible text, copyrighted
     characters.

Any gate failure returns ok=False with a reason string. The orchestrator
marks the row rejected + records in bot13_rejected.
"""
from __future__ import annotations

import base64
import re
from dataclasses import dataclass
from pathlib import Path

from shared.llm import score_json
from shared.logging import get_logger

log = get_logger("bot13.safety")


@dataclass
class SafetyResult:
    ok: bool
    reason: str | None       # None on pass; one of: regex / vision / trademark
    notes: str


# Regex of strings that must never appear in the final prompt — brand names,
# well-known people, copyrighted franchises. Not exhaustive; the vision pass
# is the backstop.
_BANNED_RE = re.compile(
    r"\b("
    r"nike|adidas|apple\b|coca[\s-]?cola|pepsi|starbucks|mcdonald|google|facebook|"
    r"instagram|twitter|tiktok|louis vuitton|gucci|rolex|ferrari|lamborghini|tesla|"
    r"disney|mickey|pikachu|pokemon|marvel|spider[\s-]?man|batman|superman|star wars|"
    r"harry potter|taylor swift|elon musk|trump|biden|putin"
    r")\b",
    re.IGNORECASE,
)


_VISION_PROMPT = """You are a commercial-stock compliance reviewer. Examine this image
and answer the JSON checklist. Be strict — any uncertainty is a FAIL.

Return ONLY JSON matching:
{
  "visible_face": bool,        // any recognizable human face
  "visible_brand": bool,       // any brand logo, trademark, product marking
  "visible_text": bool,        // any legible text, signage, captions
  "copyrighted_character": bool,
  "notes": "..."
}"""


def check_commercial_safety(prompt: str, asset_path: str | Path) -> SafetyResult:
    # Gate 1 — prompt regex.
    m = _BANNED_RE.search(prompt or "")
    if m:
        return SafetyResult(ok=False, reason="trademark", notes=f"banned_term:{m.group(1)}")

    # Gate 2 — vision pass.
    try:
        raw = score_json(
            _VISION_PROMPT,
            image_b64=base64.b64encode(Path(asset_path).read_bytes()).decode("ascii"),
            schema_hint={
                "visible_face": "bool",
                "visible_brand": "bool",
                "visible_text": "bool",
                "copyrighted_character": "bool",
                "notes": "str",
            },
        )
    except TypeError:
        # LLM router without vision support — degrade to regex-only PASS but
        # flag notes so the Telegram card surfaces it for the human.
        return SafetyResult(ok=True, reason=None, notes="vision_unavailable:regex_only")
    except Exception as e:
        log.warning("bot13.safety.vision_fail", extra={"err": str(e)})
        return SafetyResult(ok=True, reason=None, notes=f"vision_error:{e}")

    if raw.get("visible_face") or raw.get("copyrighted_character"):
        return SafetyResult(ok=False, reason="vision",
                            notes=f"face_or_character: {raw.get('notes','')[:200]}")
    if raw.get("visible_brand"):
        return SafetyResult(ok=False, reason="vision",
                            notes=f"brand: {raw.get('notes','')[:200]}")
    if raw.get("visible_text"):
        return SafetyResult(ok=False, reason="vision",
                            notes=f"text: {raw.get('notes','')[:200]}")

    return SafetyResult(ok=True, reason=None, notes=str(raw.get("notes", ""))[:200])
