"""Scrape form controls + buttons from a Fiverr page into JSON.

Uses the captured persistent profile (same as inspect script). Opens the
target page, waits for it to settle, then extracts every input/select/
textarea/button/labeled control with all their stable attributes and
surrounding labels. Writes to output/dom_dump_<page>_<ts>.json so Claude
can read it and generate selectors without needing a human to click.

Run:  poetry run python scripts/dump_fiverr_dom.py --page create_gig
      poetry run python scripts/dump_fiverr_dom.py --page orders
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import sys
import time
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[2]
_BOT_ROOT = Path(__file__).resolve().parents[1]
for p in (str(_REPO_ROOT), str(_BOT_ROOT)):
    if p not in sys.path:
        sys.path.insert(0, p)

from src import config as _cfg  # noqa: F401
from shared.resilience import session_store

ACCOUNT_ID = "fiverr_pro_buzzbuilder"
PROFILE_DIR = Path.home() / ".bot_sessions" / "bot11" / "chrome_profile"
OUT_DIR = _BOT_ROOT / "output"

PAGES = {
    "dashboard": "https://www.fiverr.com/users/{username}/seller_dashboard",
    "create_gig": "https://www.fiverr.com/users/{username}/manage_gigs/new",
    "manage_gigs": "https://www.fiverr.com/users/{username}/manage_gigs",
    "orders": "https://www.fiverr.com/users/{username}/manage_orders",
    "inbox": "https://www.fiverr.com/inbox",
}

# JS runs inside the page: walks the DOM, pulls every interesting control
# with stable attrs + accessible label. Also captures the visible button
# text set so Claude can pick the "Save & Continue" / "Publish" ones.
DOM_SCRAPE_JS = r"""
() => {
  const pick = (el, attrs) => {
    const o = {};
    for (const a of attrs) {
      const v = el.getAttribute(a);
      if (v !== null) o[a] = v;
    }
    return o;
  };
  const stable = ['id', 'name', 'type', 'placeholder', 'aria-label',
                  'aria-labelledby', 'aria-describedby', 'role',
                  'data-testid', 'data-qa', 'data-cy', 'data-test',
                  'autocomplete', 'maxlength'];
  const labelFor = (el) => {
    if (el.labels && el.labels.length) return [...el.labels].map(l => l.innerText.trim()).join(' | ');
    const al = el.getAttribute('aria-label');
    if (al) return al;
    const alb = el.getAttribute('aria-labelledby');
    if (alb) {
      const n = document.getElementById(alb);
      if (n) return n.innerText.trim();
    }
    const p = el.closest('label');
    if (p) return p.innerText.trim();
    return null;
  };
  const visible = (el) => {
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.height > 0;
  };
  const out = { url: location.href, title: document.title, inputs: [], textareas: [], selects: [], buttons: [], links: [], comboboxes: [] };
  for (const el of document.querySelectorAll('input')) {
    if (el.type === 'hidden') continue;
    out.inputs.push({ attrs: pick(el, stable), label: labelFor(el), visible: visible(el), outerStart: el.outerHTML.slice(0, 180) });
  }
  for (const el of document.querySelectorAll('textarea')) {
    out.textareas.push({ attrs: pick(el, stable), label: labelFor(el), visible: visible(el) });
  }
  for (const el of document.querySelectorAll('select')) {
    const opts = [...el.options].slice(0, 20).map(o => ({ value: o.value, text: o.innerText.trim() }));
    out.selects.push({ attrs: pick(el, stable), label: labelFor(el), options: opts, visible: visible(el) });
  }
  for (const el of document.querySelectorAll('button, [role="button"]')) {
    if (!visible(el)) continue;
    out.buttons.push({ attrs: pick(el, stable), text: (el.innerText || '').trim().slice(0, 80) });
  }
  // Custom combobox-ish dropdowns common on Fiverr (React-driven).
  for (const el of document.querySelectorAll('[role="combobox"], [role="listbox"], [aria-haspopup="listbox"], [aria-haspopup="menu"]')) {
    out.comboboxes.push({ attrs: pick(el, stable), text: (el.innerText || '').trim().slice(0, 80), visible: visible(el) });
  }
  // React-Select containers (dynamic IDs, but class suffix is stable: -container, -control).
  // Grab them with their nearest preceding label/heading so we can locate by label text.
  out.reactSelects = [];
  for (const el of document.querySelectorAll('[class*="-container"]')) {
    const cls = el.className || '';
    if (typeof cls !== 'string' || !/css-.+-container/.test(cls)) continue;
    if (!visible(el)) continue;
    // Walk up and look back through siblings for a label/heading.
    let labelText = null;
    let cur = el;
    for (let i = 0; i < 6 && cur; i++) {
      let sib = cur.previousElementSibling;
      while (sib) {
        const t = (sib.innerText || '').trim();
        if (t && t.length < 120) { labelText = t.split('\n')[0]; break; }
        sib = sib.previousElementSibling;
      }
      if (labelText) break;
      cur = cur.parentElement;
    }
    out.reactSelects.push({
      classSnippet: cls.split(' ').find(c => c.includes('-container')) || cls,
      label: labelText,
      text: (el.innerText || '').trim().slice(0, 120),
    });
  }
  // Labeled field groups — any <label> with visible text near a form control.
  out.labels = [];
  for (const el of document.querySelectorAll('label, legend, h2, h3')) {
    const t = (el.innerText || '').trim();
    if (!t || t.length > 80 || !visible(el)) continue;
    out.labels.push({ tag: el.tagName, text: t });
  }
  return out;
}
"""


async def _dump(page_key: str) -> None:
    from playwright.async_api import async_playwright

    if not session_store.load(ACCOUNT_ID):
        raise SystemExit(f"No session for {ACCOUNT_ID}. Run capture_fiverr_session.py first.")
    if not PROFILE_DIR.exists():
        raise SystemExit(f"Profile missing at {PROFILE_DIR}. Run capture first.")

    url = PAGES[page_key]
    if "{username}" in url:
        uname = os.environ.get("BOT11_FIVERR_USERNAME", "").strip()
        if not uname:
            raise SystemExit("Set BOT11_FIVERR_USERNAME in env.")
        url = url.format(username=uname)

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            channel="chrome",
            headless=False,
            viewport={"width": 1440, "height": 900},
            args=["--disable-blink-features=AutomationControlled"],
        )
        await context.add_init_script(
            "Object.defineProperty(navigator, 'webdriver', { get: () => undefined });"
        )
        restored = list(context.pages)
        page = await context.new_page()
        for pg in restored:
            try:
                await pg.close()
            except Exception:
                pass
        print(f"Navigating → {url}")
        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)
        print(f"Landed at → {page.url}")

        # Detect PerimeterX "Press & Hold" challenge.
        body_text = (await page.inner_text("body"))[:500].lower()
        if "press & hold" in body_text or "pxcr" in body_text or "needs a human touch" in body_text:
            print("\n⚠  PerimeterX challenge detected (Press & Hold).")
            print("   In the Chrome window:")
            print("   1. Press & HOLD the black 'PRESS & HOLD' button until it completes.")
            print("   2. Wait until the real Fiverr page loads (form fields visible).")
            print("   3. Then come back here and press ENTER.")
            await asyncio.get_event_loop().run_in_executor(None, input, "   Press ENTER when the form is visible → ")
            # Re-check URL and give React a bit more time to mount.
            await page.wait_for_timeout(3000)
            print(f"Now at → {page.url}")

        dom = await page.evaluate(DOM_SCRAPE_JS)
        shot = OUT_DIR / f"dom_dump_{page_key}_{int(time.time())}.png"
        await page.screenshot(path=str(shot), full_page=True)
        out_file = OUT_DIR / f"dom_dump_{page_key}_{int(time.time())}.json"
        out_file.write_text(json.dumps(dom, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"✓ Wrote {out_file}")
        print(f"  Screenshot: {shot}")
        print(f"  Counts: inputs={len(dom['inputs'])} textareas={len(dom['textareas'])} "
              f"selects={len(dom['selects'])} buttons={len(dom['buttons'])} "
              f"comboboxes={len(dom['comboboxes'])} "
              f"reactSelects={len(dom.get('reactSelects', []))} labels={len(dom.get('labels', []))}")
        await context.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--page", choices=list(PAGES), default="create_gig")
    args = ap.parse_args()
    asyncio.run(_dump(args.page))
