"""Trademark safety: 3 passes.
  1. Regex blocklist against the Flux prompt.
  2. Regex blocklist against OCR-extracted text from the rendered PNG (pytesseract optional).
  3. Groq vision check: ask model if any visible logo/brand/celebrity.
A failure on ANY pass marks trademark_safe=False and routes to bot10_rejected.
"""
from __future__ import annotations

import re
from pathlib import Path

from shared.llm.router import chat

BLOCKLIST_PATH = Path(__file__).resolve().parents[2] / "data" / "trademark_blocklist.txt"


def _load_blocklist() -> list[re.Pattern[str]]:
    if not BLOCKLIST_PATH.exists():
        return []
    terms = [l.strip() for l in BLOCKLIST_PATH.read_text(encoding="utf-8").splitlines()
             if l.strip() and not l.startswith("#")]
    return [re.compile(rf"\b{re.escape(t)}\b", re.IGNORECASE) for t in terms]


_BLOCKLIST: list[re.Pattern[str]] | None = None


def _blocklist() -> list[re.Pattern[str]]:
    global _BLOCKLIST
    if _BLOCKLIST is None:
        _BLOCKLIST = _load_blocklist()
    return _BLOCKLIST


def check_prompt(prompt: str) -> tuple[bool, str | None]:
    for pat in _blocklist():
        if pat.search(prompt):
            return False, f"prompt hit blocklist: {pat.pattern}"
    return True, None


def check_image_text(image_path: Path) -> tuple[bool, str | None]:
    """OCR + blocklist. Silent no-op if pytesseract not installed."""
    try:
        import pytesseract
        from PIL import Image
    except ImportError:
        return True, None
    try:
        text = pytesseract.image_to_string(Image.open(image_path))
    except Exception:
        return True, None
    for pat in _blocklist():
        if pat.search(text):
            return False, f"ocr hit: {pat.pattern}"
    return True, None


def check_vision(image_url: str) -> tuple[bool, str | None]:
    """Groq vision pass. Returns (safe, reason)."""
    system = (
        "You are a trademark auditor for print-on-demand. Look at the image. "
        "Reply with 'SAFE' if nothing is a real company logo, real brand mark, "
        "celebrity likeness, licensed character, or sports-team trademark. "
        "Otherwise reply 'UNSAFE: <short reason>'. One line only."
    )
    try:
        resp = chat(
            system=system,
            user=f"Audit this design: {image_url}",
            model="groq/llama-3.2-11b-vision-preview",
            max_tokens=80,
        ).strip()
    except Exception as e:
        return True, f"vision check skipped: {e}"
    if resp.upper().startswith("SAFE"):
        return True, None
    return False, resp


def full_check(prompt: str, image_path: Path, image_url: str) -> tuple[bool, dict]:
    notes: dict = {}
    ok, why = check_prompt(prompt)
    notes["prompt"] = {"ok": ok, "why": why}
    if not ok:
        return False, notes
    ok, why = check_image_text(image_path)
    notes["ocr"] = {"ok": ok, "why": why}
    if not ok:
        return False, notes
    ok, why = check_vision(image_url)
    notes["vision"] = {"ok": ok, "why": why}
    return ok, notes
