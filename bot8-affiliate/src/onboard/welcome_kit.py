"""Welcome kit — email the new affiliate with Stripe onboarding link,
tracking code, dashboard URL, and generated marketing assets.

Marketing assets:
  - 3 tweet threads (Groq)
  - 1 IG carousel copy (6 slides, Groq)
  - 1 video script (90s, Groq)
  - 1 banner image (HuggingFace Flux, on-demand)

Assets are stored on disk under output/welcome_kits/<affiliate>/, and
the email body links to the archive URL in the dashboard.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from shared.db import execute
from shared.logging import get_logger

from src import config as _cfg
from src.llm import LLMError, draft

log = get_logger("bot8.onboard.welcome_kit")

_OUT = Path(__file__).resolve().parents[2] / "output" / "welcome_kits"


def send_welcome(*, affiliate_id: str, prospect: dict[str, Any], onboarding_link: str, code: str) -> None:
    out_dir = _OUT / affiliate_id
    out_dir.mkdir(parents=True, exist_ok=True)

    assets = _generate_assets(prospect, code=code, out_dir=out_dir)
    body = _compose_email(prospect=prospect, link=onboarding_link, code=code, assets=assets)

    email = prospect.get("email")
    sent = False
    if email:
        try:
            _send_email(to=email, subject="Welcome to Ominvo Partners · your affiliate kit", body_md=body)
            sent = True
        except Exception as e:  # noqa: BLE001
            log.warning("welcome email failed for %s: %s", email, e)

    execute(
        "UPDATE bot8_affiliates SET welcome_sent_at = NOW(), welcome_sent = %s WHERE id = %s",
        (sent, affiliate_id),
    )
    # Cache the composed body + asset filenames so the operator can re-read.
    (out_dir / "manifest.json").write_text(
        json.dumps({"email_body": body, "assets": assets, "sent": sent}, indent=2),
        encoding="utf-8",
    )


def _generate_assets(prospect: dict[str, Any], *, code: str, out_dir: Path) -> dict[str, str]:
    assets: dict[str, str] = {}
    platform = prospect.get("platform", "generic")
    niche = prospect.get("niche", "smb-marketing")

    tweet_prompt = (
        "Write 3 short Twitter/X threads (3-5 tweets each) promoting Ominvo "
        f"to a {niche} audience. Ominvo helps small local businesses automate "
        f"Google review requests and monitor their reputation. Use the "
        f"referral link https://ominvo.com?ref={code} once per thread. "
        "Separate threads by '---'. No emojis."
    )
    _save_llm(tweet_prompt, out_dir / "tweet_threads.md", assets, "tweet_threads")

    carousel_prompt = (
        "Write 6 Instagram carousel slides (each 1-2 short lines) teaching "
        f"a {niche} audience why Google reviews are worth automating. End "
        f"the final slide with 'Try Ominvo → ominvo.com/?ref={code}'. No emojis."
    )
    _save_llm(carousel_prompt, out_dir / "carousel.md", assets, "carousel")

    video_prompt = (
        "Write a 90-second video script (hook, 3 beats, CTA) promoting Ominvo "
        f"for {niche}. Natural, conversational. End with: 'Check it at "
        f"ominvo.com using code {code}.'"
    )
    _save_llm(video_prompt, out_dir / "video_script.md", assets, "video_script")

    banner = _generate_banner(niche=niche, out_dir=out_dir)
    if banner:
        assets["banner_image"] = banner
    return assets


def _save_llm(prompt: str, path: Path, assets: dict[str, str], key: str) -> None:
    try:
        d = draft(prompt, prefer="groq")
    except LLMError as e:
        log.warning("llm asset %s failed: %s", key, e)
        return
    path.write_text(d.text, encoding="utf-8")
    assets[key] = str(path.name)


def _generate_banner(*, niche: str, out_dir: Path) -> str | None:
    """Flux via HuggingFace Inference API if key present."""
    from shared.config import get, is_placeholder
    hf = get("HUGGINGFACE_API_KEY")
    if is_placeholder(hf):
        return None
    import httpx
    try:
        r = httpx.post(
            "https://api-inference.huggingface.co/models/black-forest-labs/FLUX.1-schnell",
            headers={"Authorization": f"Bearer {hf}"},
            json={"inputs": f"Clean corporate banner, {niche} theme, muted blue + white, no text", "parameters": {"guidance_scale": 7.5}},
            timeout=120,
        )
        if r.status_code != 200:
            return None
        banner_path = out_dir / "banner.png"
        banner_path.write_bytes(r.content)
        return banner_path.name
    except Exception as e:  # noqa: BLE001
        log.warning("flux banner failed: %s", e)
        return None


def _compose_email(*, prospect: dict[str, Any], link: str, code: str, assets: dict[str, str]) -> str:
    dash = _cfg.affiliate_dashboard_url().rstrip("/")
    asset_list = "\n".join(f"- {name}: {fname}" for name, fname in assets.items()) or "(assets will follow)"
    return f"""Hey @{prospect.get('handle')},

Welcome to the Ominvo Partners program. Here's everything you need:

**Your tracking code:** `{code}`
**Your affiliate link:** https://ominvo.com?ref={code}
**Your dashboard:** {dash}

**1. Finish Stripe Connect onboarding (2 min, one-time):**
{link}

**2. Ready-made marketing assets** (yours to post, edit, or ignore):
{asset_list}

**3. How you get paid:**
We pay 20% of every monthly subscription from customers you refer, every
month, for as long as they stay subscribed. Paid on the 1st of each month
to the Stripe account you set up above.

Questions? Just reply to this email.

— Ominvo Partners
"""


def _send_email(*, to: str, subject: str, body_md: str) -> None:
    """Delegates to Ominvo's existing Resend wiring via shared helper."""
    try:
        from shared.email import send  # type: ignore[import-not-found]
    except Exception as e:  # noqa: BLE001
        log.warning("shared.email.send unavailable: %s", e)
        return
    send(to=to, subject=subject, markdown=body_md, from_name="Ominvo Partners")
