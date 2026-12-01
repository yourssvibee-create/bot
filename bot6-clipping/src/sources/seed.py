"""Seed source list per brand. Loaded into bot6_sources on first run, then
edit live in the DB.

Each entry is one row — brand + platform + handle + country. Priority 1 = scan
first/most. The seeds here are intentionally conservative; add more as you find
channels that deliver viral moments.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SeedSource:
    brand: str
    platform: str          # youtube / twitch / podcast / reddit
    handle: str            # YT channel id (UC...), Twitch login, podcast RSS, subreddit (no r/)
    display_name: str
    country_code: str = "US"
    priority: int = 5


SEEDS: list[SeedSource] = [
    # ─── Viral Clips: podcasts & interviews ──────────────────────────────
    SeedSource("viral_clips", "youtube",  "UCRijo3ddMTht_IHyNSNXpNQ", "DOAC — Steven Bartlett",       "UK", 1),
    SeedSource("viral_clips", "youtube",  "UCIaH-gZIVC432YRjNVvnyCA", "Chris Williamson — Modern Wisdom", "UK", 2),
    SeedSource("viral_clips", "youtube",  "UCzQUP1qoWDoEbmsQxvdjxgQ", "Joe Rogan Experience",          "US", 2),
    SeedSource("viral_clips", "youtube",  "UC2UXDak6o7rBm23k3Vv5dww", "Tim Ferriss",                   "US", 3),
    SeedSource("viral_clips", "youtube",  "UCGq-a57w-aPwyi3pW7XLiHw", "Lex Fridman",                   "US", 2),
    SeedSource("viral_clips", "youtube",  "UCnQC_G5Xsjhp9fEJKuIcrSw", "Shawn Ryan Show",               "US", 1),
    SeedSource("viral_clips", "youtube",  "UCywRWwYUNBzJkldfaoedl4w", "Theo Von — This Past Weekend",  "US", 1),
    SeedSource("viral_clips", "podcast",  "https://feeds.simplecast.com/4T39_jAj", "Hamish & Andy",    "AU", 3),
    SeedSource("viral_clips", "reddit",   "PodcastClips",                "Podcast Clips subreddit",    "US", 4),

    # ─── GTA6Vault: 80% GTA 6 + 20% other hot titles ─────────────────────
    SeedSource("gta6vault", "youtube",    "UC1u9Yhy_XrWy32YLaXmA-UQ", "Rockstar Games",                "US", 1),
    SeedSource("gta6vault", "youtube",    "UCKqH_9mk1waLgBiL2vT5b9g", "GTA 6 News — leaks/updates",    "US", 1),
    SeedSource("gta6vault", "reddit",     "GTA6",                         "r/GTA6",                    "US", 1),
    SeedSource("gta6vault", "reddit",     "gaming",                       "r/gaming (GTA6 posts)",     "US", 3),
    SeedSource("gta6vault", "twitch",     "kaicenat",                     "Kai Cenat (GTA6 playthroughs)", "US", 2),
    SeedSource("gta6vault", "twitch",     "xqc",                          "xQc",                       "US", 2),
    SeedSource("gta6vault", "twitch",     "clix",                         "Clix",                      "US", 3),

    # ─── Controversies: hot takes / drama ────────────────────────────────
    SeedSource("controversies", "reddit", "LivestreamFail",               "r/LivestreamFail",          "US", 1),
    SeedSource("controversies", "reddit", "Drama",                        "r/Drama",                   "US", 3),
    SeedSource("controversies", "youtube","UCPIvT-zcQl2H0vabdXJGcpg", "Keemstar — DramaAlert",         "US", 2),
    SeedSource("controversies", "youtube","UCGXfJc4lXLmsBiKapHWUd-g", "DramaEverywhere",               "US", 3),
    SeedSource("controversies", "twitch", "hasanabi",                     "HasanAbi",                  "US", 2),
]
