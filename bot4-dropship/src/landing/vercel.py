"""Per-product Next.js landing page + Vercel API deploy.

Each product gets a page at `/<slug>` on `shop.ominvo.com` (handled by
Vercel) with schema.org Product markup and a Shopify deep-link CTA.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

import httpx
from jinja2 import Template

from shared.config import get, is_placeholder
from shared.logging import get_logger

log = get_logger("bot4.landing.vercel")

PAGE_TEMPLATE = Template("""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>{{ seo_title }}</title>
<meta name="description" content="{{ seo_description }}" />
<meta property="og:title" content="{{ seo_title }}" />
<meta property="og:description" content="{{ seo_description }}" />
<meta property="og:image" content="{{ main_image }}" />
<script type="application/ld+json">{{ schema_json | safe }}</script>
<style>
  body{font-family:system-ui,sans-serif;margin:0;padding:0;background:#fafafa;color:#111}
  main{max-width:720px;margin:0 auto;padding:32px}
  img{max-width:100%;border-radius:12px}
  .cta{display:inline-block;background:#111;color:#fff;padding:14px 28px;border-radius:999px;text-decoration:none;font-weight:600;margin-top:16px}
  ul{padding-left:20px}
</style>
</head><body>
<main>
  <img src="{{ main_image }}" alt="{{ title }}" />
  <h1>{{ title }}</h1>
  <p>{{ description }}</p>
  <ul>{% for b in bullets %}<li>{{ b }}</li>{% endfor %}</ul>
  <a class="cta" href="{{ shopify_url }}">Buy now — ${{ price }}</a>
  <h2>FAQ</h2>
  {% for q in faq %}<p><b>{{ q.q }}</b><br>{{ q.a }}</p>{% endfor %}
</main>
</body></html>
""")


@dataclass
class LandingResult:
    slug: str
    url: str
    vercel_deployment_id: str | None


def _schema_json(title: str, description: str, image: str, price: float, url: str) -> str:
    data = {
        "@context": "https://schema.org/",
        "@type": "Product",
        "name": title,
        "description": description,
        "image": image,
        "offers": {"@type": "Offer", "price": f"{price:.2f}", "priceCurrency": "USD", "url": url, "availability": "https://schema.org/InStock"},
    }
    return json.dumps(data)


def deploy_landing(
    slug: str,
    *,
    title: str,
    description: str,
    bullets: list[str],
    faq: list[dict],
    main_image: str,
    price: float,
    shopify_url: str,
    seo_title: str,
    seo_description: str,
) -> LandingResult:
    html = PAGE_TEMPLATE.render(
        title=title, description=description, bullets=bullets, faq=faq,
        main_image=main_image, price=price, shopify_url=shopify_url,
        seo_title=seo_title, seo_description=seo_description,
        schema_json=_schema_json(title, description, main_image, price, shopify_url),
    )

    token = get("BOT14_VERCEL_TOKEN")
    if is_placeholder(token):
        # No Vercel key — write locally for preview + skip deploy.
        local = Path(__file__).resolve().parents[2] / "output" / "landing" / f"{slug}.html"
        local.parent.mkdir(parents=True, exist_ok=True)
        local.write_text(html, encoding="utf-8")
        log.info("[DRY] landing written %s", local)
        return LandingResult(slug=slug, url=f"file://{local}", vercel_deployment_id=None)

    payload = {
        "name": f"bot4-landing-{slug}",
        "files": [{"file": "index.html", "data": html}],
        "projectSettings": {"framework": None},
        "target": "production",
    }
    try:
        r = httpx.post(
            "https://api.vercel.com/v13/deployments",
            headers={"Authorization": f"Bearer {token}"}, json=payload, timeout=60,
        )
        r.raise_for_status()
        data = r.json()
    except Exception as e:  # noqa: BLE001
        log.warning("vercel deploy failed: %s", e)
        return LandingResult(slug=slug, url="", vercel_deployment_id=None)
    url = f"https://{data.get('url', '')}"
    return LandingResult(slug=slug, url=url, vercel_deployment_id=data.get("id"))
