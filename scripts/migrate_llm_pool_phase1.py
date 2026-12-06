#!/usr/bin/env python3
"""Phase 1 migration: consolidate per-bot LLM keys into /.env.pool.

Rerunnable. On each run:

1. Reads every bot_*/\.env (and optional .env.local), finds env vars that match
   known LLM-provider patterns, and dedupes them by value.
2. Backs up each modified .env to .env.bak.pre-pool-migration (once).
3. Removes LLM-provider KEY vars from per-bot .env files, keeping model-name
   routing hints (GROQ_MODEL_DRAFT, GEMINI_MODEL_SCORE, …).
4. Writes the consolidated /.env.pool at the repo root with LLM_POOL_<PROV>_<N>
   naming. Existing extra keys already in /.env.pool are preserved.
5. Appends BOTn_LLM_SOFT_CAP / HARD_CAP / PREFERRED_PROVIDER / OVERRIDE_RATE_LIMIT
   to each bot's .env if not already present.

**This script never embeds API keys.** It only reads what's already on disk
and in /.env.pool. If you need to seed a new key, add it to /.env.pool
directly.
"""
from __future__ import annotations

import re
import shutil
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# Soft caps per spec. Tune after a week of analyzer output.
SOFT_CAPS = {
    "bot1": 1500, "bot2": 5000, "bot3": 1000, "bot4": 1500, "bot5": 3000,
    "bot6": 3500, "bot7": 500, "bot8": 1500, "bot9": 1000,
    "bot10": 1500, "bot11": 1500, "bot12": 1500, "bot13": 1500,
    "bot14": 1500, "bot15": 1500, "bot16": 1500, "bot17": 1500,
}

BOT_DIRS = {
    "bot1": "bot1-intent-hijacker", "bot2": "bot2-social-factory",
    "bot3": "bot3-digital-products", "bot4": "bot4-dropship",
    "bot5": "bot5-faceless-video", "bot6": "bot6-clipping",
    "bot7": "bot7-maps-scraper", "bot8": "bot8-affiliate",
    "bot9": "bot9-newsletter", "bot10": "bot10-etsy-pod",
    "bot11": "bot11-fiverr", "bot12": "bot12-tiktok-shop",
    "bot13": "bot13-stock-photo", "bot14": "bot14-gta-maps",
    "bot15": "bot15-twitch-analytics", "bot16": "bot16-music-sfx",
    "bot17": "bot17-drop-service",
}

PROVIDER_PATTERNS = [
    (re.compile(r"^(?:BOT\d+_)?GROQ_API_KEY(?:_\d+)?$"), "GROQ"),
    (re.compile(r"^(?:BOT\d+_)?GEMINI_API_KEY(?:_\d+)?$"), "GEMINI"),
    (re.compile(r"^(?:BOT\d+_)?GOOGLE_AI_(?:API_)?KEY(?:_\d+)?$"), "GEMINI"),
    (re.compile(r"^(?:BOT\d+_)?NVIDIA_API_KEY(?:_\d+)?$"), "NVIDIA"),
    (re.compile(r"^(?:BOT\d+_)?NVIDIA_NIM(?:_API_KEY)?(?:_\d+)?$"), "NVIDIA"),
    (re.compile(r"^(?:BOT\d+_)?OPENROUTER_API_KEY(?:_\d+)?$"), "OPENROUTER"),
    (re.compile(r"^(?:BOT\d+_)?(?:HUGGINGFACE_API_KEY|HUGGINGFACE_API_TOKEN|HF_TOKEN|HF_API_KEY)(?:_\d+)?$"), "HUGGINGFACE"),
    (re.compile(r"^(?:BOT\d+_)?COHERE_API_KEY(?:_\d+)?$"), "COHERE"),
    (re.compile(r"^(?:BOT\d+_)?(?:CLOUDFLARE_AI_TOKEN|CF_WORKERS_AI(?:_TOKEN)?|CF_AI_TOKEN)(?:_\d+)?$"), "CLOUDFLARE"),
    (re.compile(r"^(?:BOT\d+_)?(?:ZAI_API_KEY|GLM_API_KEY)(?:_\d+)?$"), "ZAI"),
    (re.compile(r"^(?:BOT\d+_)?SILICONFLOW_API_KEY(?:_\d+)?$"), "SILICONFLOW"),
]

MODEL_HINT_RE = re.compile(
    r"^(?:BOT\d+_)?(GROQ|GEMINI|NVIDIA|OPENROUTER|COHERE|HUGGINGFACE|CF|CLOUDFLARE|ZAI|SILICONFLOW)_MODEL(_|$)",
    re.IGNORECASE,
)


def classify(var: str) -> str | None:
    if MODEL_HINT_RE.match(var):
        return None
    for pat, prov in PROVIDER_PATTERNS:
        if pat.match(var):
            return prov
    return None


def mask(k: str) -> str:
    if len(k) < 10:
        return "****"
    return f"{k[:4]}…{k[-4:]}"


def parse_env(path: Path):
    if not path.exists():
        return []
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s or s.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        out.append((key.strip(), val.strip()))
    return out


def load_existing_pool(path: Path) -> dict[str, dict[str, str]]:
    """Read /.env.pool, return {PROVIDER: {value: slot_name}}."""
    pool: dict[str, dict[str, str]] = defaultdict(dict)
    if not path.exists():
        return pool
    pat = re.compile(r"^LLM_POOL_([A-Z]+)_(\d+)=(.+)$")
    for line in path.read_text(encoding="utf-8").splitlines():
        m = pat.match(line.strip())
        if not m:
            continue
        prov, _n, val = m.group(1), m.group(2), m.group(3)
        pool[prov][val] = m.group(0).split("=", 1)[0]
    return pool


def build_pool_config(bot_id: str) -> str:
    N = bot_id.upper()
    cap = SOFT_CAPS.get(bot_id, 1500)
    return (
        "# ---- LLM pool per-bot settings ----\n"
        f"{N}_LLM_SOFT_CAP={cap}\n"
        f"{N}_LLM_HARD_CAP=20000\n"
        f"{N}_PREFERRED_PROVIDER=\n"
        f"{N}_LLM_OVERRIDE_RATE_LIMIT=5\n"
    )


def main() -> int:
    pool_path = ROOT / ".env.pool"
    pool = load_existing_pool(pool_path)
    placeholder_values = {"", "TODO", "placeholder", "...", "hf_...", "PASTE"}

    for bot_id, dirname in BOT_DIRS.items():
        env_path = ROOT / dirname / ".env"
        parsed = parse_env(env_path)
        for key, val in parsed:
            if not val or val.startswith("TODO") or val.startswith("PASTE") or val in placeholder_values:
                continue
            prov = classify(key)
            if prov and val not in pool[prov]:
                pool[prov][val] = f"{bot_id}:{key}"
            elif re.match(r"^(?:BOT\d+_)?CF_API_TOKEN(_\d+)?$", key) and val.startswith("cfat_"):
                pool["CLOUDFLARE"].setdefault(val, f"{bot_id}:{key}")

    priority = [
        ("GEMINI", "Google AI Studio (Gemini) — 1500 req/day/key"),
        ("GROQ", "Groq — 1000 req/day/key"),
        ("CLOUDFLARE", "Cloudflare Workers AI — 10k Neurons/day/key"),
        ("OPENROUTER", "OpenRouter free — 50 req/day/key"),
        ("COHERE", "Cohere — 1000/mo/key"),
        ("NVIDIA", "NVIDIA NIM — 40 RPM/key"),
        ("HUGGINGFACE", "Hugging Face — varies"),
        ("ZAI", "Z.ai (GLM Flash) — low"),
        ("SILICONFLOW", "SiliconFlow — fixed quota"),
    ]

    lines = [
        "# Shared LLM Pool",
        "# Consolidated by scripts/migrate_llm_pool_phase1.py — DO NOT commit.",
        "",
    ]
    counts = {}
    for prov, label in priority:
        keys = list(pool.get(prov, {}).keys())
        counts[prov] = len(keys)
        lines.append(f"# {label} ({len(keys)} keys)")
        for i, k in enumerate(keys, start=1):
            lines.append(f"LLM_POOL_{prov}_{i}={k}")
        lines.append("")
    pool_path.write_text("\n".join(lines), encoding="utf-8")

    # Rewrite per-bot .env.
    for bot_id, dirname in BOT_DIRS.items():
        env_path = ROOT / dirname / ".env"
        pool_cfg = build_pool_config(bot_id)
        if not env_path.exists():
            env_path.write_text(
                "# LLM keys moved to /.env.pool and accessed via shared/llm.py\n"
                "# Per-bot LLM settings below are routing hints only.\n\n"
                + pool_cfg,
                encoding="utf-8",
            )
            continue

        bak = env_path.with_name(".env.bak.pre-pool-migration")
        if not bak.exists():
            shutil.copy2(env_path, bak)

        raw = env_path.read_text(encoding="utf-8").splitlines()
        new_lines, removed = [], []
        for line in raw:
            s = line.strip()
            if not s or s.startswith("#") or "=" not in line:
                new_lines.append(line)
                continue
            key = line.partition("=")[0].strip()
            is_cf = (re.match(r"^(?:BOT\d+_)?CF_API_TOKEN(_\d+)?$", key)
                     and line.partition("=")[2].strip().startswith("cfat_"))
            if classify(key) or is_cf:
                removed.append(key)
                continue
            new_lines.append(line)

        header = "# LLM keys moved to /.env.pool and accessed via shared/llm.py"
        if not any(header in ln for ln in new_lines[:5]):
            new_lines = [header,
                         "# Per-bot LLM settings below are routing hints only.",
                         ""] + new_lines
        if f"{bot_id.upper()}_LLM_SOFT_CAP" not in "\n".join(new_lines):
            if new_lines and new_lines[-1].strip():
                new_lines.append("")
            new_lines.append(pool_cfg)

        env_path.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        if removed:
            print(f"  {bot_id}: removed {len(removed)} LLM var(s)")

    print("\n=== Phase 1 complete ===")
    total = 0
    for prov, label in priority:
        total += counts[prov]
        print(f"  {prov:<12} {counts[prov]:>3}  ({label})")
    print(f"  {'TOTAL':<12} {total:>3}")
    print(f"\nWrote: {pool_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
