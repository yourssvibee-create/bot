# Bot 20 — AI Music & SFX Pack Factory

**Status:** ⚪ not started · **ETA live:** Dec 16

## One-liner
Generates 50 royalty-free audio tracks/day with Suno + Stable Audio Open, auto-uploads to AudioJungle + Pond5 + Bandcamp as contributor, bundles into packs for Gumroad/Whop sale. Pure passive stock-asset residual.

## Flow
1. Nightly 02:00 UTC — concept scraper (AudioJungle / Pond5 / Pinterest trending).
2. LLM pool scores: demand × saturation × marketability.
3. Suno API generates 20 tracks + Stable Audio Open generates 30 tracks.
4. Edge-TTS + Coqui XTTS-v2 for voice packs (intros, notification tones).
5. Audio QA pass (librosa for BPM/mix balance).
6. Metadata gen: title + description + 40 keywords + category.
7. Telegram batch approval (20-track grid card per batch).
8. 4-platform upload: AudioJungle (API + nodriver) / Pond5 (FTP) / Bandcamp (API) / Gumroad (bundle).
9. Pinterest + Behance promo pin dispatcher (reuse Bot 17).
10. Daily royalty poll + reconcile to Supabase.

## Infra
GHA crons · Supabase (6 tables) · reuses Bot 17 FTP module + Bot 3 bundle pipeline · Suno + Stable Audio Open + Edge-TTS · Pinterest/Behance via Bot 17 Playwright.

## Target
**$100–500/mo passive by Feb**, compounding like Bot 17.

## Shared modules
Wires into `shared/`: `resilience/`, `research/`, `llm.py`, `notify.py`, `approval_poll_core.py`, `virality/`, `browser_pool.py`.
