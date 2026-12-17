# Bot 16 — AI Music & SFX Pack Factory Voice Pack

Status: scope locked 2026-12-04. Pre-launch; all uploads dry-run until `BOT16_UPLOAD_LIVE=true`.

**Renumber note:** README header reads "Bot 20" (pre 2026-12-05 renumber). Current env prefix is `BOT16_`.

## What Bot 16 is

Suno API (20 tracks/day) + Stable Audio Open (30 tracks/day) + Edge-TTS / Coqui XTTS-v2 (voice packs) → librosa QA pass → Groq writes title + 40 keywords + category → Telegram batch approval → upload to **AudioJungle (API + nodriver), Pond5 (FTP), Bandcamp (API), Gumroad (bundle)** → Pinterest + Behance promo pin dispatcher reusing Bot 13's playwright → daily royalty poll.

**Monetization:** marketplace royalties + bundled pack sales on Gumroad/Whop. Target: **$100–500/mo passive by Feb 2027**, compounding like Bot 13.

## Voice — the one rule

**Describe the sound, not the artist.** Buyers searching AudioJungle want "upbeat corporate background music 120 BPM" — not "a track I made on a rainy Tuesday". Titles, descriptions, and keyword sets are search-utility. The only place personality lives is the Gumroad pack page.

Three rules every listing must pass:

1. **BPM + mood + use case in the title** — `"Upbeat Corporate Background Music 120 BPM — Product Launch / Explainer"`. First 40 characters must carry the mood and use case.
2. **Real waveform preview, not AI album art, as the listing hero.** AI cover art reads as slop; waveform-with-metadata reads as asset.
3. **License clarity inline in the description.** Royalty-free, extended license rules, commercial use terms — one line each, no legalese paragraphs.

## Ominvo umbrella values still apply

- **We-not-I.** Any Gumroad pack page or promo pin says "we built this pack" / "our studio". Marketplace listing descriptions are impersonal (describe the track) — this is fine and also avoids triggering AI-authorship-attribution policies that are still shifting on some platforms.
- **US English only.** `color`, `organize`, `favorite`. No British spelling in titles, descriptions, keywords, or pack pages.
- **Transparent about AI generation.** AudioJungle, Bandcamp, Pond5 each have evolving AI-content policies — every listing is tagged with the AI-generation flag where the platform offers one. Suno + Stable Audio Open lineage recorded in `bot16_tracks.generator`. **Do not upload AI-generated music to platforms whose current TOS prohibit it** — maintain a `BOT16_PLATFORM_AI_ALLOWED` allowlist and refuse any upload where the target platform is not on it.
- **No banned claims.** Never claim "royalty-free forever" (licenses have terms); never claim exclusivity; never claim the music is "handcrafted" or "composed by a human".

## Blocked topics / content (hard gate)

- Vocals with recognizable celebrity timbre (Suno + voice-clone combinations can approach imitation — regex-reject prompt tokens of real artist names).
- Audio that closely matches melodies of commercial songs (librosa pitch-contour check against a seed library of 500 top-40 hooks; reject if cosine similarity > 0.85).
- Explicit lyrics, hate speech, or sampled copyrighted recordings.
- Children's lullabies / nursery rhymes on platforms with minor-safety rules.
- "Royalty-free Beatles-style" / "Royalty-free Taylor Swift type beat" — any `"[real artist]-style"` prompt is rejected by the prompt-safety regex.

## Cadence

- **Generation:** nightly 02:00 UTC, 50 tracks/day (20 Suno + 30 Stable Audio Open) + 5 voice-pack tracks (Edge-TTS / Coqui).
- **QA + metadata + approval:** 04:00 UTC daily batch card (20-track grid).
- **Upload:** staggered within platform caps below.
- **Promo (Pinterest/Behance):** 2 pins/day per Bot 16 Pinterest account (separate pool from Bot 10 and Bot 13).
- **Royalty poll:** daily 06:00 UTC, weekly Telegram digest Sundays.

## Rate limits + account separation

| Platform | Daily cap | Notes |
|---|---|---|
| AudioJungle (Envato) | 20 tracks/day | API + nodriver fallback; AI-flag mandatory |
| Pond5 | 20 tracks/day | FTP + metadata CSV; AI-flag mandatory |
| Bandcamp | 10 tracks/day | API; artist page is Bot 16-dedicated |
| Gumroad bundle | 1 pack/week | — |
| Pinterest (bot16 account) | 2 pins/day | Separate from bot10 (10/day Etsy) and bot13 (3/day stock) |
| Behance | 1 collection/week | Playwright |
| Whop | 1 pack/month | — |

Each marketplace has a Bot 16-dedicated contributor account; do not pool with Bot 13.

## Guardrail: `BOT16_UPLOAD_LIVE=false` by default

- Publisher raises `PermissionError` unless env true AND Telegram batch-approval tap recorded.
- Pre-flight refuses upload if the target platform is not on `BOT16_PLATFORM_AI_ALLOWED`.
- Pre-flight refuses upload if BPM detection or waveform QA failed.

## Winner / loser gates

- **Winner:** track > 10 downloads in first 60 days → generate 3 companion tracks in the same BPM/mood/key within 14 days; bundle winners into next month's Gumroad pack.
- **Loser:** track with 0 downloads in 180 days → leave live (no cost) but mark genre+BPM+mood combo cold in `bot16_mood_performance`; stop generating that combo for 30 days.
- **Dedup:** melodic-contour similarity check (librosa, 180-day window) + title SimHash (Hamming <8).
- **Pack composition rule:** no Gumroad pack contains more than 1 "winner" from a single genre — forces diversity so buyers get range, not 10 near-duplicates.

## FTC / disclosure

- Every marketplace listing carries the platform's AI-content flag where offered.
- Gumroad / Whop pack descriptions state "AI-assisted composition" in the first 300 characters.
- Pinterest / Behance / IG captions carry `#aimusic` / `#aiaudio` / platform-preferred tag.
- Never imply human performance ("I played", "I sang", "live recording").

## Shared infra

- Telegram approvals via `shared/approval_poll_core.py` — callback prefix `b16:`.
- LLM via `shared/llm/router.py` — Bot 16 caps: `BOT16_LLM_DAILY_SOFT=600`, hard cap 1200 (metadata generation only; audio generation is on Suno/SAO, not the LLM pool).
- Playwright reuses Bot 13's Pinterest/Behance adapters.
- FTP reuses Bot 13's module; Bandcamp API is new to Bot 16.
