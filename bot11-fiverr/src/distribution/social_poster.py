"""Bot14 → bot2 adapter bridge: post one gig to Facebook, Instagram, X,
Pinterest, TikTok, YouTube by reusing bot2's PlaywrightAdapter subclasses.

No duplication: bot2 already owns the adapters, session storage, and
platform selectors. This module just imports them, hands over a `PostContent`
built from a bot11 gig, and records attempts in `bot11_posts`.

The persistent Chrome profiles under bot2-social-factory/.playwright-profiles/
are shared by both bots — capture_social_sessions.py in bot11 writes to the
same dirs bot2's adapters read.
"""
from __future__ import annotations

import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Optional

# Make the repo root importable for `shared.*`.
_REPO_ROOT = Path(__file__).resolve().parents[3]
_BOT2_ROOT = _REPO_ROOT / "bot2-social-factory"
if str(_REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(_REPO_ROOT))

from shared.db import execute  # noqa: E402
from shared.logging import get_logger  # noqa: E402

log = get_logger("bot11.distribution.social")

# bot2 and bot11 both use `src` as their top-level package name — a naive
# `from src.x import ...` would resolve to whichever got imported first.
# Load bot2's adapter modules under the alias `_bot2_src` instead so the
# two bots' namespaces never collide.
def _load_bot2_modules():
    import importlib.util as _iu
    import types as _types
    pkg = _types.ModuleType("_bot2_src")
    pkg.__path__ = [str(_BOT2_ROOT / "src")]  # mark as a package
    sys.modules["_bot2_src"] = pkg

    for name in ("base_adapter", "playwright_adapters"):
        path = _BOT2_ROOT / "src" / name
        if path.is_dir():
            # package — load via its __init__
            init = path / "__init__.py"
            spec = _iu.spec_from_file_location(f"_bot2_src.{name}", str(init),
                                               submodule_search_locations=[str(path)])
        else:
            spec = _iu.spec_from_file_location(f"_bot2_src.{name}", str(path.with_suffix('.py')))
        mod = _iu.module_from_spec(spec)
        sys.modules[f"_bot2_src.{name}"] = mod
        spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return sys.modules["_bot2_src.base_adapter"], sys.modules["_bot2_src.playwright_adapters"]


_ba, _pa = _load_bot2_modules()
PostContent = _ba.PostContent
PostResult = _ba.PostResult
FacebookAdapter = _pa.FacebookAdapter
InstagramAdapter = _pa.InstagramAdapter
PinterestAdapter = _pa.PinterestAdapter
TikTokAdapter = _pa.TikTokAdapter
XAdapter = _pa.XAdapter
YouTubeAdapter = _pa.YouTubeAdapter

# Content-type → platform defaults. bot11 gig promo is a short caption + image
# (and optional video). Carousels/long-form are owned by bot2's own pipeline.
# TikTok disabled — bot2 adapter available but TikTok upload URL blocks
# scripted navigation (ERR_ABORTED). Re-enable by adding "tiktok": TikTokAdapter
# once a working session capture path is in place.
ADAPTERS: dict[str, type] = {
    "facebook":  FacebookAdapter,
    "instagram": InstagramAdapter,
    "x":         XAdapter,
    "pinterest": PinterestAdapter,
    "youtube":   YouTubeAdapter,
}


@dataclass
class GigPromo:
    gig_id: str
    gig_url: str                    # e.g. https://www.fiverr.com/nishantaduttaa/write-seo-blog-posts
    caption: str                    # pre-written per-platform promo copy
    image_paths: list[Path]         # Fiverr-compliant JPGs from asset_generator
    video_path: Optional[Path] = None


async def _post_one(platform: str, promo: GigPromo, dry_run: bool) -> PostResult:
    cls = ADAPTERS.get(platform)
    if cls is None:
        return PostResult(ok=False, platform=platform, error=f"no adapter for {platform}")

    adapter = cls(dry_run=dry_run, headless=True)
    try:
        await adapter.login()
        # Platforms that require video (TikTok, YouTube) need the compliant MP4;
        # the rest use the first image. bot2 adapters accept local paths.
        media: list[str] = []
        if platform in ("tiktok", "youtube") and promo.video_path:
            media = [str(promo.video_path)]
        elif platform in ("tiktok", "youtube"):
            # No video → skip these platforms (they can't post without it).
            return PostResult(ok=False, platform=platform, error="no_video_for_video_platform")
        elif promo.image_paths:
            media = [str(promo.image_paths[0])]
        caption = promo.caption
        if promo.gig_url and platform in ("x", "pinterest", "facebook"):
            caption = f"{caption}\n\n{promo.gig_url}"
        result = await adapter.post(PostContent(
            content_type="promo",
            caption=caption,
            media_urls=media,
            extra={"gig_id": promo.gig_id, "gig_url": promo.gig_url},
        ))
        return result
    except Exception as e:
        log.warning("social.post_exc platform=%s err=%s", platform, e)
        return PostResult(ok=False, platform=platform, error=str(e)[:400])
    finally:
        try: await adapter.close()
        except Exception: pass


async def post_everywhere(promo: GigPromo, *, platforms: Optional[list[str]] = None,
                          dry_run: bool = False) -> dict[str, PostResult]:
    """Post the gig promo to every platform (sequentially — one browser at a time).

    Records every attempt to bot11_posts regardless of outcome.
    """
    targets = platforms or list(ADAPTERS)
    out: dict[str, PostResult] = {}
    for p in targets:
        res = await _post_one(p, promo, dry_run)
        out[p] = res
        try:
            execute(
                "INSERT INTO bot11_posts (gig_id, platform, content, media_urls, "
                "posted_at, post_url, status, fallback_attempts, error_log) "
                "VALUES (%s, %s, %s, %s, NOW(), %s, %s, %s, %s)",
                (
                    promo.gig_id, p, promo.caption,
                    [str(x) for x in (promo.image_paths or [])],
                    res.external_url,
                    "posted" if res.ok else "failed",
                    0,
                    res.error or "",
                ),
            )
        except Exception as e:
            log.warning("social.db_write_failed platform=%s err=%s", p, e)
    return out


def post_everywhere_sync(promo: GigPromo, **kw) -> dict[str, PostResult]:
    return asyncio.run(post_everywhere(promo, **kw))
