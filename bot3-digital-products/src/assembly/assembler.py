"""PDF + PPTX + ZIP assemblers.

PDF: HTML (Jinja2) → pdfkit → wkhtmltopdf. Requires wkhtmltopdf on PATH
in the render runner; GHA runners get it via apt.
PPTX: python-pptx template filled with chapters.
ZIP: bundles PDF + PPTX + cover + resources index for marketplaces that
want a multi-file download (Gumroad supports this).
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

from jinja2 import Template

from shared.logging import get_logger

from src.content import ProductContent

log = get_logger("bot3.assembly")


PDF_TEMPLATE = Template("""<!doctype html>
<html><head><meta charset="utf-8"><title>{{ title }}</title>
<style>
  body{font-family:Georgia,serif;color:#111;max-width:760px;margin:60px auto;line-height:1.6}
  h1{font-size:40px;margin-bottom:0}
  h2{font-size:28px;margin-top:48px;border-bottom:2px solid #000;padding-bottom:8px}
  .quote{border-left:4px solid #d4af37;padding:12px 20px;margin:24px 0;font-style:italic;color:#555}
  .steps{background:#faf7ef;padding:16px 20px;margin:16px 0;border-radius:6px}
  .steps li{margin:6px 0}
  footer{margin-top:80px;color:#888;font-size:14px}
</style></head><body>
<h1>{{ title }}</h1>
<p><em>{{ niche }}</em></p>
{% for c in chapters %}
<h2>{{ c.heading }}</h2>
<div>{{ c.body | replace('\n','<br>') }}</div>
{% if c.pull_quote %}<div class="quote">{{ c.pull_quote }}</div>{% endif %}
{% if c.action_steps %}
<div class="steps"><b>Action steps</b><ul>{% for s in c.action_steps %}<li>{{ s }}</li>{% endfor %}</ul></div>
{% endif %}
{% endfor %}
<footer>Published by Ominvo</footer>
</body></html>
""")


def assemble_pdf(content: ProductContent, out: Path) -> Path:
    html = PDF_TEMPLATE.render(title=content.title, niche=content.niche, chapters=content.chapters)
    out.parent.mkdir(parents=True, exist_ok=True)
    try:
        import pdfkit  # heavy import
        pdfkit.from_string(html, str(out))
    except Exception as e:  # noqa: BLE001
        # wkhtmltopdf missing — write the HTML next to the intended PDF
        # so the pipeline doesn't stall pre-provisioning.
        log.warning("pdfkit failed (%s); writing html fallback", e)
        out.with_suffix(".html").write_text(html, encoding="utf-8")
        out.write_bytes(b"")
    return out


def assemble_pptx(content: ProductContent, out: Path) -> Path:
    from pptx import Presentation  # heavy import
    from pptx.util import Inches, Pt

    out.parent.mkdir(parents=True, exist_ok=True)
    pres = Presentation()
    # Title slide
    s = pres.slides.add_slide(pres.slide_layouts[0])
    s.shapes.title.text = content.title
    try:
        s.placeholders[1].text = content.niche
    except Exception:  # noqa: BLE001
        pass
    # One slide per chapter
    for c in content.chapters:
        slide = pres.slides.add_slide(pres.slide_layouts[1])
        slide.shapes.title.text = c.heading
        try:
            tf = slide.placeholders[1].text_frame
            tf.text = c.body[:800]
            for step in c.action_steps[:4]:
                p = tf.add_paragraph()
                p.text = "• " + step
                p.font.size = Pt(14)
        except Exception:  # noqa: BLE001
            pass
    pres.save(str(out))
    return out


def bundle_zip(files: list[Path], out: Path) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in files:
            if f.exists() and f.stat().st_size > 0:
                zf.write(f, arcname=f.name)
    log.info("zip %s (%d files)", out, len(files))
    return out
