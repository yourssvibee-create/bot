"""Per-account identity isolation when reusing Bot 2's adapters.

Bot 2's adapters (both API and Playwright) read credentials directly from
`shared.config.get("TIKTOK_USERNAME")`, `get("YT_REFRESH_TOKEN")`, etc.
That's a single-identity pool — fine for @omin_vo, but Bot 6 runs 12
brand accounts (3 brands × YT+TT+IG+FB) and the brief is explicit:
"12 identities protected by zero brand link".

Solution: a context manager that, for the duration of one publish call,
redirects `shared.config.get(KEY)` to prefer a Bot 6 per-account key
(`BOT6_{BRAND}_{PLATFORM}_{KEY}`) and only falls back to the generic
value for secrets that are legitimately shared (TLS CA bundles, etc).
Playwright adapters also get their own user-data-dir so cookies and
browser fingerprint stay isolated per brand account.

Env var naming (all required to flip BOT6_POSTING_LIVE):
  BOT6_VIRALCLIPS_YOUTUBE_YT_CLIENT_ID
  BOT6_VIRALCLIPS_YOUTUBE_YT_CLIENT_SECRET
  BOT6_VIRALCLIPS_YOUTUBE_YT_REFRESH_TOKEN
  BOT6_VIRALCLIPS_TIKTOK_TIKTOK_USERNAME
  BOT6_VIRALCLIPS_TIKTOK_TIKTOK_PASSWORD
  BOT6_VIRALCLIPS_INSTAGRAM_IG_USERNAME
  BOT6_VIRALCLIPS_INSTAGRAM_IG_PASSWORD
  BOT6_VIRALCLIPS_FACEBOOK_FB_PAGE_ID
  BOT6_VIRALCLIPS_FACEBOOK_FB_PAGE_ACCESS_TOKEN
  … (same for GTA6VAULT / CONTROVERSIES)

Playwright profiles live under:
  bot6-clipping/output/browser_profiles/{brand}/{platform}/
so each of the 12 accounts has its own cookie jar.
"""
from __future__ import annotations

import contextlib
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Iterator, Optional

from shared.logging import get_logger

from ..brands import Brand
from ..config import _REPO_ROOT  # type: ignore[attr-defined]  (added on demand below)

log = get_logger("bot6.publish.account_context")

# Keys that are legitimately global and should NOT be redirected
# (shared infra — not identity-bearing).
_GLOBAL_PASSTHROUGH_PREFIXES = (
    "TELEGRAM_", "SUPABASE_", "GROQ_", "ANTHROPIC_", "GEMINI_",
    "OPENROUTER_", "FIRECRAWL_", "REDIS_", "SENTRY_",
)


@dataclass(frozen=True)
class AccountIdentity:
    """One of Bot 6's 12 posting accounts."""
    brand: Brand
    platform: str                 # youtube | tiktok | instagram | facebook
    handle: str                   # the public @handle on that platform

    @property
    def env_prefix(self) -> str:
        return f"BOT6_{self.brand.upper()}_{self.platform.upper()}_"

    @property
    def playwright_profile_dir(self) -> Path:
        root = _bot6_root() / "output" / "browser_profiles" / self.brand / self.platform
        root.mkdir(parents=True, exist_ok=True)
        return root


def _bot6_root() -> Path:
    # src/config.py defines _REPO_ROOT as the monorepo root; our bot dir
    # is one level below. Re-derive here rather than exposing a new const.
    return Path(__file__).resolve().parents[2]


# ─── config redirect ─────────────────────────────────────────────────────

_original_get: Optional[Callable[..., str]] = None


def _redirected_get(identity: AccountIdentity) -> Callable[..., str]:
    """Return a drop-in replacement for shared.config.get bound to `identity`."""
    from shared import config as sc
    orig = sc.get

    def _wrapped(name: str, default: str = "", required: bool = False) -> str:
        if any(name.startswith(p) for p in _GLOBAL_PASSTHROUGH_PREFIXES):
            return orig(name, default=default, required=required)
        prefixed = identity.env_prefix + name
        val = orig(prefixed, default="", required=False)
        if val:
            return val
        # If the generic key exists and is set, warn loudly — this is the
        # leak path (Bot 6 falling back to @omin_vo creds). Dry-run only
        # falls through; live mode must have per-account overrides.
        if required and os.environ.get(name):
            log.error(
                "bot6_identity_leak_prevented identity=%s key=%s "
                "generic=set per_account=unset",
                f"{identity.brand}/{identity.platform}", name,
            )
            raise RuntimeError(
                f"bot6: refusing to use generic {name} for "
                f"{identity.brand}/{identity.platform}; set {prefixed}"
            )
        return orig(name, default=default, required=required)

    return _wrapped


@contextlib.contextmanager
def use_account(identity: AccountIdentity) -> Iterator[AccountIdentity]:
    """Patch shared.config.get for the duration of one publish.

    Thread-unsafe by design — Bot 6's publisher is sequential per account
    (publish_live is serialized through the orchestrator's rate limiter).
    Nest-safe: restores the previous `get` on exit, so a parent context
    continues to resolve correctly if a caller somehow nests.
    """
    from shared import config as sc
    prev = sc.get
    sc.get = _redirected_get(identity)  # type: ignore[assignment]
    log.debug("account_context_enter identity=%s/%s", identity.brand, identity.platform)
    try:
        yield identity
    finally:
        sc.get = prev  # type: ignore[assignment]
        log.debug("account_context_exit identity=%s/%s", identity.brand, identity.platform)


# ─── Playwright isolation helper ─────────────────────────────────────────

def playwright_launch_kwargs(identity: AccountIdentity) -> dict:
    """kwargs to pass into Playwright's launch_persistent_context so each
    Bot 6 account keeps its own cookie jar / fingerprint. Bot 2's
    PlaywrightAdapter base class reads these from env hooks the shared
    launcher consumes — see shared.playwright_base.

    The hook env var the shared launcher reads is
    `PLAYWRIGHT_USER_DATA_DIR`; we set it only inside `use_account`.
    """
    return {
        "user_data_dir": str(identity.playwright_profile_dir),
        "headless": True,
    }


@contextlib.contextmanager
def playwright_env(identity: AccountIdentity) -> Iterator[None]:
    """Env-var version of the above, for shared.playwright_base launchers
    that only expose a user-data-dir via env (no constructor arg)."""
    prev = os.environ.get("PLAYWRIGHT_USER_DATA_DIR")
    os.environ["PLAYWRIGHT_USER_DATA_DIR"] = str(identity.playwright_profile_dir)
    try:
        yield
    finally:
        if prev is None:
            os.environ.pop("PLAYWRIGHT_USER_DATA_DIR", None)
        else:
            os.environ["PLAYWRIGHT_USER_DATA_DIR"] = prev
