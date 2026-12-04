"""Thin bridge over bot2-social-factory's adapters.

Platform -> adapter class map. API adapters are preferred where tokens
exist (YouTube), Playwright falls back for the rest (TikTok, Instagram,
Facebook) since the Meta Graph API gatekeeps Reels behind an app-review
that isn't worth running for Bot 6's spray-and-pray account grid.

We reuse Bot 2's adapter CODE (login flows, upload mechanics, selectors)
but inject Bot 6's own identity on every call via
`src.publish.account_context.use_account`: the per-account env prefix
`BOT6_{BRAND}_{PLATFORM}_*` overrides the generic secrets, and each
Playwright account gets its own user-data-dir so cookie jars and
browser fingerprints stay isolated. Without this, Bot 6 would log every
one of its 12 brand accounts into @omin_vo and the 12-identity rule
would collapse on day one.

We *do not* touch bot2's config loader at import time — only its
adapter classes, which only pull from shared.config/shared.db. That
keeps bot2's require_bot_id guard from firing when we import from
inside bot6's runtime.
"""
from __future__ import annotations

import asyncio
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

# Expose bot2 package without altering its runtime.
_BOT2_ROOT = Path(__file__).resolve().parents[3] / "bot2-social-factory"
if str(_BOT2_ROOT) not in sys.path:
    sys.path.insert(0, str(_BOT2_ROOT))

from shared.logging import get_logger  # noqa: E402

from .account_context import AccountIdentity, playwright_env, use_account  # noqa: E402

log = get_logger("bot6.publish.bridge")


@dataclass
class PublishRequest:
    platform: str          # youtube | tiktok | instagram | facebook
    video_path: Path
    caption: str
    identity: AccountIdentity    # which Bot 6 brand account posts this
    dry_run: bool = True


@dataclass
class PublishResult:
    ok: bool
    platform: str
    external_url: Optional[str] = None
    error: Optional[str] = None


def _adapter_for(platform: str, dry_run: bool):
    """Return (adapter_instance, kind) where kind is 'api' or 'playwright'."""
    p = platform.lower()
    if p == "youtube":
        from src.api_adapters.youtube import YoutubeAPIAdapter  # type: ignore
        return YoutubeAPIAdapter(dry_run=dry_run), "api"
    if p == "tiktok":
        from src.playwright_adapters.tiktok import TiktokAdapter  # type: ignore
        return TiktokAdapter(dry_run=dry_run), "playwright"
    if p == "instagram":
        from src.playwright_adapters.instagram import InstagramAdapter  # type: ignore
        return InstagramAdapter(dry_run=dry_run), "playwright"
    if p == "facebook":
        from src.playwright_adapters.facebook import FacebookAdapter  # type: ignore
        return FacebookAdapter(dry_run=dry_run), "playwright"
    raise ValueError(f"unsupported platform: {platform}")


async def _post_async(req: PublishRequest) -> PublishResult:
    """Run the Bot 2 adapter inside Bot 6's per-account identity context.

    `use_account` redirects `shared.config.get(NAME)` to prefer
    `BOT6_{BRAND}_{PLATFORM}_{NAME}`, and `playwright_env` points the
    shared launcher at this account's own user-data-dir. The adapter
    code itself is unchanged — it still reads `TIKTOK_USERNAME` etc,
    it just resolves to this account's creds instead of Bot 2's.
    """
    identity = req.identity
    with use_account(identity), playwright_env(identity):
        try:
            adapter, _kind = _adapter_for(req.platform, dry_run=req.dry_run)
        except Exception as e:  # noqa: BLE001
            return PublishResult(ok=False, platform=req.platform, error=f"adapter_load:{e}")

        from src.base_adapter import PostContent  # type: ignore

        content = PostContent(
            content_type="reel",
            caption=req.caption,
            media_urls=[str(req.video_path)],
        )
        try:
            if not req.dry_run:
                await adapter.login()
            result = await adapter.post(content)
            await adapter.close()
        except Exception as e:  # noqa: BLE001
            log.warning(
                "bridge post failed identity=%s/%s platform=%s: %s",
                identity.brand, identity.handle, req.platform, e,
            )
            try:
                await adapter.close()
            except Exception:  # noqa: BLE001
                pass
            return PublishResult(ok=False, platform=req.platform, error=str(e)[:400])

        return PublishResult(
            ok=bool(getattr(result, "ok", False)),
            platform=req.platform,
            external_url=getattr(result, "external_url", None),
            error=getattr(result, "error", None),
        )


def post_sync(req: PublishRequest) -> PublishResult:
    """Sync wrapper for the orchestrator."""
    return asyncio.run(_post_async(req))
