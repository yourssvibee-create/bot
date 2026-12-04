# Bot 18 — GTA 5 Race Map Factory + Pitcher

**Status:** ⚪ not started · **ETA live:** Dec 23

## One-liner
Procedurally generates GTA 5 race map `.json` files, uploads to Rockstar Social Club, pitches to streamers/YouTubers for shoutouts and premium pack sales.

## Flow
1. Nightly 01:00 UTC — procedural map generator emits 5–10 race `.json` configs (standard / GTA race / stunt / arena variants).
2. Validate maps (path-check, bounds-check, playability-check).
3. Flux generates a GTA-styled preview card per map.
4. Telegram approval card: preview + stats + playtest prediction.
5. On tap → Camoufox session on Rockstar Social Club uploads + publishes map; store Social Club link in `bot14_maps.rsc_url`.
6. Every 4 days: pitch worker DMs top 200 GTA creators (YouTube / Twitch / X) — "Built you a custom race — [link] — want to stream it?"
7. Shoutout tracker + monthly premium pack bundler.

## Map generator pipeline
1. **Region picker** — predefined Los Santos bounding boxes (Airport, Vinewood Hills, Grove St, Blaine County, Port, Downtown, Mt Chiliad, Sandy Shores); Groq picks region matching race type + difficulty.
2. **Race type + ruleset** — standard road, stunt (ramps/loops/boost pads), GTA race (weapons + destructible props), rally (offroad, time-locked), arena (destruction).
3. **Checkpoint path generation** — seed start XYZ; Perlin noise + A* on pre-baked drivable-surface mask; 8–20 checkpoints, 150–800m apart; closed loop or point-to-point per race type; no <30° turns unless stunt.
4. **Prop placement** (stunt / GTA / arena) — catalog of ~200 prop IDs; place at checkpoint transitions where height/speed profile calls for them; no clipping into buildings or roads.
5. **Metadata** — vehicle class, lap count (1–10), time of day + weather, Groq-written title (32 char) + description (300 char).
6. **Export** — emit Rockstar Content Creator `.json` (community-reversed schema: `trackID`, `checkpoints[]`, `props[]`, `rules{}`); validate against `ContentCreatorValidator`.
7. **Upload** — Camoufox on `socialclub.rockstargames.com` → Content Creator → Import → publish → capture permalink.

## Non-obvious enablers
- **Pre-baked drivable-surface mask** — one-time scrape from community `.ymap` extracts + OpenIV exports, saved as a NumPy mask so checkpoints always land on drivable ground.
- **Community-reversed Creator `.json` schema** — documented on gta5-mods.com forums + Guadmaz Map Editor repo; generator emits valid Creator-importable files with no per-upload reverse engineering.

## Infra
GHA cron · Supabase (5 tables) · Camoufox (Rockstar — heaviest anti-bot in stack) · YouTube Data + Twitch Helix APIs for creator scraping · Resend email + nodriver DMs · Gumroad for premium pack sales · Flux for preview cards.

## Target
$200–1500/mo mixed (shoutout deals + pack sales + Cfx Marketplace if accepted).

## Shared modules
Wires into `shared/`: `resilience/`, `research/`, `llm.py`, `notify.py`, `approval_poll_core.py`, `virality/`, `browser_pool.py` (Patchright + Camoufox + nodriver fallback chain).
