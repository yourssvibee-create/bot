"""Per-platform caption generation for a Bot 4 hook.

Takes a rendered Hook (see hook_generator.py) and emits platform-shaped
captions. Each caption passes through Bot 2's anti_pillar gate in
mode="shop" before it's considered valid.

Platforms (LinkedIn deliberately excluded per the brief):
  tiktok · instagram · youtube_shorts · pinterest · reddit
  facebook_marketplace · x · threads

Reddit uses the review-style post template (brief §Reddit). Facebook
Marketplace uses the listing description, not a promo caption. X and
Threads get a one-line caption — never a thread.
"""
from __future__ import annotations

import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

_REPO_ROOT = Path(__file__).resolve().parents[3]
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

# Resolve Bot 2's anti_pillar without the package name colliding with
# bot4's own `src/`: load the module directly from file.
import importlib.util as _iu
_BOT2_AP = _REPO_ROOT / "bot2-social-factory" / "src" / "anti_pillar.py"
if _BOT2_AP.is_file():
    _spec = _iu.spec_from_file_location("_bot2_anti_pillar", str(_BOT2_AP))
    _ap = _iu.module_from_spec(_spec)                   # type: ignore[arg-type]
    # Python 3.14's dataclass decorator reads sys.modules[module].__dict__
    # during _is_type resolution; register before exec_module so @dataclass
    # calls in the loaded file succeed.
    sys.modules["_bot2_anti_pillar"] = _ap
    _spec.loader.exec_module(_ap)                       # type: ignore[union-attr]
else:                                                   # pragma: no cover
    _ap = None

from shared.logging import get_logger

from .hook_generator import Hook

log = get_logger("bot4.content.captions")


PLATFORMS: tuple[str, ...] = (
    "tiktok", "instagram", "youtube_shorts", "pinterest",
    "reddit", "facebook_marketplace", "x", "threads",
)


@dataclass(frozen=True)
class Caption:
    platform: str
    body: str
    anti_pillar_findings: tuple[str, ...]  # empty tuple = passes shop_mode gate

    @property
    def is_clean(self) -> bool:
        return not self.anti_pillar_findings


def _short_caption(hook: Hook) -> str:
    # TikTok / IG Reels / YouTube Shorts / X / Threads — one line.
    return f"{hook.objection_handler}".strip()


def _pinterest_title(hook: Hook) -> str:
    # Keyword-front-loaded, under 40 chars. Pin title is separate from the
    # description; downstream renderer overlays text on the static frame.
    base = hook.opener.strip().rstrip(".!?")
    return base[:40]


def _reddit_body(hook: Hook, product: dict) -> str:
    # Review-style, 2-3 sentences specific to use case. Link goes in a
    # top-level comment, NOT in the body — the body template reflects that.
    title = product.get("title", "this product")
    use_case = product.get("use_case", "something I'd been putting off")
    return (
        f"Bought {title} last month for {use_case}. Surprised how well it works.\n\n"
        f"{hook.voiceover.strip()}\n\n"
        "Happy to answer questions if useful."
    )


def _fb_marketplace_body(hook: Hook, product: dict) -> str:
    title = product.get("title", "Item")
    outcome = product.get("outcome", "works as described")
    return (
        f"{title}\n\n"
        f"{outcome}. Free shipping.\n"
        f"Details + photos: shop.ominvo.com\n"
        f"DM if interested."
    )


def _build_body(platform: str, hook: Hook, product: dict) -> str:
    if platform in {"tiktok", "instagram", "youtube_shorts", "x", "threads"}:
        return _short_caption(hook)
    if platform == "pinterest":
        return _pinterest_title(hook)
    if platform == "reddit":
        return _reddit_body(hook, product)
    if platform == "facebook_marketplace":
        return _fb_marketplace_body(hook, product)
    raise ValueError(f"unknown platform: {platform}")


def _findings_for(text: str, platform: str) -> tuple[str, ...]:
    if _ap is None:                                 # pragma: no cover
        return ()
    gate_platform = {
        "tiktok": "tiktok",
        "instagram": "instagram",
        "youtube_shorts": "youtube",
        "pinterest": "pinterest",
        "reddit": "reddit",
        "facebook_marketplace": "facebook",
        "x": "x",
        "threads": "threads",
    }.get(platform, "")
    findings = _ap.check(text, platform=gate_platform, mode="shop")
    return tuple(f"{f.rule}:{f.span}" for f in findings)


def generate_for_platforms(
    hook: Hook,
    product: dict,
    platforms: Iterable[str] = PLATFORMS,
) -> list[Caption]:
    """Produce one Caption per platform. Each runs through the shop-mode gate.

    The gate's findings ride on the Caption; downstream (dispatch) decides
    whether to drop flagged captions or route them to the approval card.
    """
    out: list[Caption] = []
    for platform in platforms:
        if platform not in PLATFORMS:
            raise ValueError(f"unsupported platform: {platform}")
        body = _build_body(platform, hook, product)
        findings = _findings_for(body, platform)
        if findings:
            log.info("caption_flagged platform=%s findings=%s", platform, findings)
        out.append(Caption(platform=platform, body=body, anti_pillar_findings=findings))
    return out


__all__ = ["Caption", "PLATFORMS", "generate_for_platforms"]
