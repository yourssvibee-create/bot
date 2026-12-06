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

Already applied to the `unit1-outreach` project on 2026-12-06.

## GitHub Actions mirror

Workflows today still pass legacy `GROQ_API_KEY` / `GEMINI_API_KEY` secrets.
Those keep working — `key_pool` reads legacy prefixes as a fallback.

When you're ready to consolidate:

1. In GitHub → Settings → Secrets, add 21 repo secrets with the exact names
   `scripts/gha_pool_env_block.py` prints (`LLM_POOL_GEMINI_1 …
   LLM_POOL_ZAI_1`). Values are whatever is in your `/.env.pool`.
2. Also add `CLOUDFLARE_ACCOUNT_ID` (value: `4a5077dff5f5d086dea75f3b00397d08`).
3. Paste the generated env-block under every bot workflow's `env:` key, or
   factor it out into a reusable workflow.
4. Once the pool secrets are set, you can delete the legacy `GROQ_API_KEY`
   et al secrets and the corresponding `env:` lines in each workflow. The
   router keeps running the same code; keys just come from the new names.

## Live-ping results (2026-12-06)

7/9 providers responded OK on first live ping from `/.env.pool`:

| provider    | status | notes |
|-------------|--------|-------|
| gemini      | OK     | gemini-3.5-flash-lite |
| groq        | OK     | openai/gpt-oss-120b (needs ≥32 max_tokens for reasoning) |
| cloudflare  | OK     | @cf/meta/llama-3.1-8b-instruct |
| openrouter  | OK     | baidu/ernie-5.5-flash-preview:free |
| cohere      | OK     | command-r-08-2024 |
| nvidia      | OK     | minimaxai/minimax-m3.1-flash |
| zai         | OK     | glm-4.5-flash |
| huggingface | FAIL   | 402: HF Inference Providers require PRO sub or prepaid credits |
| siliconflow | FAIL   | 402: account balance insufficient |
| grok        | SKIP   | no keys yet |

HF and SiliconFlow need account top-up outside of code.
