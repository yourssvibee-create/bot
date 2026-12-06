# LLM Pool — Migration Notes (Day 16)

The shared pool landed in 5 phases. If you're reading this to wire a new bot
in, or to upgrade an existing one, here's the short version.

## What already happens for free

Every call that goes through `shared.llm.draft` / `score_json` /
`draft_attributed` / `chat` now:

1. Reads keys from `/.env.pool` (`LLM_POOL_<PROVIDER>_<N>`) via the pool.
2. Writes one row to `llm_usage` after each attempt (best-effort; DB failures
   never break the call).
3. Increments the per-bot daily counter in `pool_state`.

No code change is required to get telemetry. Bot1 and bot2 are already covered.

## What's opt-in

The soft-cap check, the 4-worker override gate, and the hard-cap stop only
run via the new `shared.llm.call()` / `acall()` entry point:

```python
from shared.llm import call as llm_call, LLMCappedError, LLMWasteRejectedError

try:
    result = llm_call(
        bot_id="bot6",
        task="hook_gen",
        prompt="write 3 hook lines for a clip of…",
        preferred_provider="groq",  # or omit for default rotation
    )
    text = result.text
except LLMCappedError:
    # Over soft cap. Decide whether this call is important enough to retry.
    try:
        result = llm_call(bot_id="bot6", task="hook_gen", prompt=…,
                          retry=True, retry_reason="user explicitly asked")
        text = result.text
    except LLMWasteRejectedError as e:
        # 4-worker gate rejected. e.reason explains which worker failed.
        text = fallback()
```

The result is a `LLMResponse` dataclass with `.text`, `.provider`,
`.latency_ms`, `.served_from_cache`, `.override_used`, `.verdicts`.

## Per-bot caps

Each bot's `.env` carries four knobs:

- `BOTn_LLM_SOFT_CAP` — daily call cap, soft (triggers 4-worker gate on retry)
- `BOTn_LLM_HARD_CAP` — daily call cap, cannot be overridden
- `BOTn_PREFERRED_PROVIDER` — blank for rotation, else `gemini` / `groq` / …
- `BOTn_LLM_OVERRIDE_RATE_LIMIT` — max overrides approvable per hour

Defaults were seeded from the Phase-1 migration. The nightly analyzer
recommends adjustments weekly.

## Bots that still use `draft` / `score_json` directly

All of these keep working. They do **not** currently enforce soft caps. If
a bot starts wasting calls, either migrate its call sites to `call()` or
tighten its hard cap and let the analyzer surface the churn.

- `bot1-intent-hijacker/src/drafter.py`, `scoring.py` — typed Pydantic score_json
- `bot2-social-factory/src/content_generator.py`, `router/text_router.py`
- `bot4-dropship/src/content/hook_generator.py`
- `bot6-clipping/src/approval/hooks.py`, `brands/_llm.py`, `scoring/virality.py`
- `bot8-affiliate/src/outreach/personalizer.py`
- `bot10-etsy-pod/src/llm.py`, `design/trademark.py` — uses `chat()` sync shim
- `bot12-tiktok-shop/src/validators/mute_test.py`
- `bot13-stock-photo/src/{concepts,metadata,prompts,safety}/*.py`
- `bot17-drop-service/src/{discover,intake,outreach,qa}/*.py`

## Supabase tables

Apply once per environment:

```sql
-- shared/sql/004_llm_pool.sql
```
