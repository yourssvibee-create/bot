# `shared/llm` — multi-provider LLM facade

Multi-provider LLM facade behind one `draft()` / `score_json()` call. The
router walks `LLM_PROVIDER_ORDER`, retries on 429 / 5xx / empty-output /
JSON-validation failure, and raises `LLMExhaustedError` only when every
provider has failed.

**Pool status (Dec 18, 2026):**

- **Chat rotation:** Gemini → Groq → Cloudflare → OpenRouter → Cohere → NVIDIA → Z.ai → SiliconFlow (free models only).
- **HuggingFace** — *excluded from the chat pool Dec 18* (all 8 free accounts exhausted their one-time Inference Providers credits; every call now returns HTTP 402). The provider file is kept and HF keys are still used by `shared/media/image_pool.py` for image generation. To re-enable chat set `HUGGINGFACE_CHAT_ENABLED=1`.
- **SiliconFlow** — restricted to free-tier models (`Qwen2.5-7B-Instruct`, `Qwen2-7B-Instruct`, `DeepSeek-V2-Lite`, `GLM-4-9B-Chat`). Any other model raises `ProviderError`.
- **Grok** — not wired. No keys, no placeholder in rotation.

```python
from shared.llm import draft, score_json, LLMExhaustedError
text = await draft("You are a helpful commenter.", "Say hi in 10 words.")
```

Adding a fifth provider is a one-file add under `providers/` plus a line in
`router.PROVIDER_REGISTRY`.

## API keys are per-bot, never shared.

The code in this package is reusable across every bot in this monorepo —
but the keys that back it must stay **isolated per unit**.

* Each bot folder has its own `.env` with its own `GROQ_API_KEY`,
  `GEMINI_API_KEY`, `NVIDIA_API_KEY`, `OPENROUTER_API_KEY`, each
  registered under that bot's own Gmail (and, for paid tiers, its own
  billing).
* `shared.config.load_env()` enforces this: it looks for the `.env`
  **in the bot folder only** (same directory as `pyproject.toml`). It does
  not walk up to the repo root, and it refuses to load if a stray `.env`
  exists at the repo root.
* `shared.config.require_bot_id()` further enforces that `BOT_ID=<botN>`
  is set, with the value whitelisted in `KNOWN_BOT_IDS`. The router tags
  every log line with that `bot_id`; if a future bot accidentally loads
  Unit 1's keys, the logs will scream.

### Current ownership (as of 2026-11)

| Unit | Bots | Gmails holding the LLM keys |
|---|---|---|
| **Unit 1** | bot1, bot2 | `yourssvibee@gmail.com`, `ominvoo@gmail.com` |
| Unit 2+ | TBD | **register fresh keys under that unit's own Gmails — never copy Unit 1's** |

### Rules for the next bot

1. `cp bot1-intent-hijacker/.env.example botN/.env`
2. Change `BOT_ID=bot1` → `BOT_ID=botN`.
3. Create fresh Groq / Gemini / NVIDIA / OpenRouter accounts under the
   unit's own Gmail and paste those keys into `botN/.env`.
4. Add `botN` to `shared.config.KNOWN_BOT_IDS` if not present.
5. Never commit the `.env`. Never put a `.env` at the repo root.
