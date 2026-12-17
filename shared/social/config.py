"""Per-platform API versions, scopes, and rate limits."""
from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class PlatformConfig:
    name: str
    api_base: str
    api_version: str
    scopes: tuple[str, ...]
    posts_per_day: int
    requests_per_minute: int
    token_ttl_hint_seconds: int  # 0 means long-lived / no refresh


PLATFORMS: dict[str, PlatformConfig] = {
    "tiktok": PlatformConfig(
        name="tiktok",
        api_base="https://open.tiktokapis.com",
        api_version="v2",
        scopes=("video.upload", "video.publish", "user.info.basic"),
        posts_per_day=15,
        requests_per_minute=6,
        token_ttl_hint_seconds=86400,
    ),
    "meta": PlatformConfig(
        name="meta",
        api_base="https://graph.facebook.com",
        api_version="v21.0",
        scopes=("pages_manage_posts", "pages_read_engagement",
                "instagram_basic", "instagram_content_publish"),
        posts_per_day=25,
        requests_per_minute=30,
        token_ttl_hint_seconds=0,  # long-lived page tokens don't expire
    ),
    "pinterest": PlatformConfig(
        name="pinterest",
        api_base="https://api.pinterest.com",
        api_version="v5",
        scopes=("boards:read", "pins:read", "pins:write", "user_accounts:read"),
        posts_per_day=25,
        requests_per_minute=10,
        token_ttl_hint_seconds=2592000,  # 30 days
    ),
    "linkedin": PlatformConfig(
        name="linkedin",
        api_base="https://api.linkedin.com",
        api_version="202411",
        scopes=("w_member_social", "r_liteprofile"),
        posts_per_day=20,
        requests_per_minute=10,
        token_ttl_hint_seconds=5184000,  # 60 days
    ),
    "youtube": PlatformConfig(
        name="youtube",
        api_base="https://www.googleapis.com",
        api_version="v3",
        scopes=("https://www.googleapis.com/auth/youtube.upload",
                "https://www.googleapis.com/auth/youtube"),
        posts_per_day=6,
        requests_per_minute=10,
        token_ttl_hint_seconds=3600,  # refresh gives new bearer
    ),
    "x": PlatformConfig(
        name="x",
        api_base="https://api.twitter.com",
        api_version="2",
        scopes=("tweet.read", "tweet.write", "users.read", "offline.access"),
        posts_per_day=17,  # free tier cap
        requests_per_minute=5,
        token_ttl_hint_seconds=7200,
    ),
    "reddit": PlatformConfig(
        name="reddit",
        api_base="https://oauth.reddit.com",
        api_version="",
        scopes=("identity", "submit", "read"),
        posts_per_day=10,
        requests_per_minute=60,
        token_ttl_hint_seconds=3600,
    ),
}


def get(platform: str) -> PlatformConfig:
    try:
        return PLATFORMS[platform]
    except KeyError:
        raise ValueError(f"Unknown social platform: {platform!r}") from None
