# Bot 13 — Stock Photo / AI Art Voice Pack

Status: scope locked 2026-12-02. Pre-launch; all uploads dry-run until `BOT13_UPLOAD_LIVE=true`.

**Renumber note:** README header still reads "Bot 17" (pre 2026-12-05 renumber). Env prefix and this voice pack use the current `BOT13_` prefix.

## What Bot 13 is

Flux + Real-ESRGAN generate 50–200 commercial-high-demand stock images/day → uploaded to **Adobe Stock, Shutterstock, Freepik, Pond5** as a free contributor → royalties collected per download/license. Discovery is driven by Pinterest pins + Behance portfolio + weekly IG curations. The product is the file, not us.

**Monetization:** royalty streams ($0.25–$2 per download, $20–$100 extended licenses). Long-tail SEO + Pinterest discovery funnel.

## Voice — the one rule

**Neutral professional. The image speaks; we don't.** Captions, descriptions, and keyword sets are search-utility, not editorial — a buyer searching "isolated product on white" wants matching keywords, not personality. This is the one bot in the fleet that is almost voiceless by design.

Ominvo core values still apply:

- **We-not-I.** Attribution on any discovery post (Pinterest / Behance / IG) says "we" / "our studio" / the brand name — never "I made this".
- **US English only.** `color`, `organization`, `optimize` — not British. Validator rejects `-ise` / `-our` endings.
- **Transparent about being AI.** Every uploaded image is tagged with the platform's AI-generated flag where one exists (Adobe Stock, Shutterstock, Freepik all require it). Never hide it, never claim handcraft. Pinterest / Behance / IG captions include `#aiart` or equivalent.
- **No banned claims.** No "sold 10,000 licenses" type unverifiable social proof; no "featured in Vogue" type platform-affiliation claim.

## Blocked topics (hard gate — regex + Groq vision)

- Recognizable faces (Flux prompt enforces faceless / back-turned / silhouette).
- Brand logos, trademarked product designs, copyrighted characters.
- Visible readable text (common Flux failure — "stock photo" written on the image ruins commercial use).
- Medical/clinical scenes implying diagnosis, dosage, or treatment outcomes.
- Weapons, graphic violence, explicit content, minors.
- Flags + political/religious iconography (per Adobe/Shutterstock editorial content rules).
- Stock-cliché faceplants: handshakes over city skylines, light-bulb-lightning-bolts, "AI robot touching human finger" slop.

## Cadence

- **Generation:** nightly 02:00 UTC, 50–200 images/day across 4 angle types × 2–3 palettes.
- **Upload:** staggered, once approved — see rate limits below.
- **Pinterest promo:** 3 pins/day per primary Pinterest account (bot13 pool, separate from bot10 Etsy pool — do not share 10/day cap).
- **Behance portfolio:** 1 collection/week, grouped by niche.
- **Instagram curation:** 1 curated grid post/week; stories 3×/week.

## Rate limits (per day, per platform account)

| Platform | Daily cap | Notes |
|---|---|---|
| Adobe Stock | 100 | API; AI-tag mandatory on every upload |
| Shutterstock | 100 | API; AI-tag mandatory |
| Freepik | 200 | API; higher-tier free contributor |
| Pond5 | 50 | FTP upload; metadata CSV |
| Pinterest (bot13 account) | 3 pins/day | Separate from bot10's 10/day — do not pool |
| Behance | 1 collection/week | Playwright; human-tier pacing |
| Instagram | 1 grid + 3 stories/week | Via Bot 2 adapter |

## Winner / loser gates

- **Winner:** image > 20 downloads in first 30 days → generate 2 companion variants in the same style/palette and upload within 7 days (the lift compounds; marketplace recommender boosts "more like this").
- **Loser:** image with 0 downloads in 90 days → leave live (no cost to keep) but mark concept family as cold in `bot13_angle_performance`; stop generating more in that family.
- **Dedup:** SimHash on prompt + image perceptual hash, **90-day window**, Hamming <8. (Note: bot10 uses a 60-day window for POD designs; the 90-day window here is intentional — stock marketplaces index slowly and a near-dup within 60 days is still a near-dup to the indexer.)

## FTC / disclosure

- Every image metadata record must carry `ai_generated=true` and the generator (`"flux-dev"`, `"flux-pro"`, `"stable-diffusion-xl"`). Upload fails the pre-flight if the flag is absent on any platform that offers the field.
- Pinterest / Behance / IG captions that promote a specific image include `#aiart` or `#digitalart` + the platform's preferred AI tag.
- No undisclosed stock-of-stock (never re-upload a competitor's image, obviously; also never use another contributor's real-photo reference without license).

## Account separation + routing

- Bot 13 runs on its **own** Pinterest/Behance/IG accounts, not the Ominvo brand accounts used by Bot 2. Stock contributor accounts tolerate different cadence than brand accounts.
- If a buyer DMs Bot 13's discovery account with an inquiry, route to Telegram for manual response — no auto-reply, no opt-out list (one-way discovery → marketplace funnel).
