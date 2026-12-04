"""Open Fiverr wizard, you fill it manually, script dumps DOM on every
step change in the background. Exits only when you close the Chrome window.

Run:  poetry run python scripts/watch_wizard.py

Flow:
  1. Chrome opens on Create Gig.
  2. You press & hold to pass PerimeterX.
  3. You fill Step 1, click Save & Continue.
  4. Script detects the state change (URL changed or form signature changed)
     and dumps the new page's DOM + a screenshot — NO manual trigger.
  5. Repeat for every step until Publish. Close Chrome when done.

Each dump lands in output/watch_<N>_<label>_<ts>.json + .png.
Watch the terminal — each dump prints its path.
"""
from __future__ import annotations

import asyncio
import hashlib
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
POLL_SEC = 2.5

DOM_SCRAPE_JS = r"""
() => {
  const pick = (el, attrs) => { const o = {}; for (const a of attrs) { const v = el.getAttribute(a); if (v !== null) o[a] = v; } return o; };
  const stable = ['id','name','type','placeholder','aria-label','aria-labelledby','role','data-testid','data-qa','maxlength','value'];
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const labelFor = (el) => {
    if (el.labels && el.labels.length) return [...el.labels].map(l => l.innerText.trim()).join(' | ');
    const al = el.getAttribute('aria-label'); if (al) return al;
    const p = el.closest('label'); if (p) return p.innerText.trim();
    return null;
  };
  const out = { url: location.href, title: document.title, inputs: [], textareas: [], selects: [], buttons: [], reactSelects: [], labels: [], headings: [], tabs: [] };
  for (const el of document.querySelectorAll('input')) {
    if (el.type === 'hidden') continue;
    if (!visible(el) && !(el.id || '').includes('react-select')) continue;
    out.inputs.push({ attrs: pick(el, stable), label: labelFor(el), outerStart: el.outerHTML.slice(0, 220) });
  }
  for (const el of document.querySelectorAll('textarea')) {
    out.textareas.push({ attrs: pick(el, stable), label: labelFor(el), visible: visible(el), value: (el.value||'').slice(0,80) });
  }
  for (const el of document.querySelectorAll('select')) {
    const opts = [...el.options].slice(0, 30).map(o => ({ value: o.value, text: o.innerText.trim() }));
    out.selects.push({ attrs: pick(el, stable), label: labelFor(el), options: opts });
  }
  for (const el of document.querySelectorAll('button, [role="button"]')) {
    if (!visible(el)) continue;
    out.buttons.push({ attrs: pick(el, stable), text: (el.innerText || '').trim().slice(0, 80) });
  }
  for (const el of document.querySelectorAll('[class*="-container"]')) {
    const cls = el.className || '';
    if (typeof cls !== 'string' || !/orca-combo-box-container|css-.+-container/.test(cls)) continue;
    if (!visible(el)) continue;
    let labelText = null;
    let cur = el;
    for (let i = 0; i < 6 && cur; i++) {
      let sib = cur.previousElementSibling;
      while (sib) { const t = (sib.innerText || '').trim(); if (t && t.length < 120) { labelText = t.split('\n')[0]; break; } sib = sib.previousElementSibling; }
      if (labelText) break;
      cur = cur.parentElement;
    }
    out.reactSelects.push({ classSnippet: (cls.match(/[\w-]*-container/) || [cls])[0], label: labelText, text: (el.innerText || '').trim().slice(0, 150) });
  }
  for (const el of document.querySelectorAll('[role="tab"]')) {
    if (!visible(el)) continue;
    out.tabs.push({ attrs: pick(el, stable), text: (el.innerText || '').trim().slice(0, 60) });
  }
  for (const el of document.querySelectorAll('label, legend, h1, h2, h3')) {
    const t = (el.innerText || '').trim();
    if (!t || t.length > 120 || !visible(el)) continue;
    (el.tagName.startsWith('H') ? out.headings : out.labels).push({ tag: el.tagName, text: t });
  }
  return out;
}
"""

# Lightweight signature that changes when the user advances a step but not
# on tiny edits (typing a letter won't dump). Hashes visible headings +
# button texts + label texts + active tab IDs.
SIG_JS = r"""
() => {
  const vis = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const parts = [location.pathname + location.search];
  for (const el of document.querySelectorAll('h1,h2,h3,label,button,[role="tab"],[role="button"]')) {
    if (!vis(el)) continue;
    const t = (el.innerText || '').trim();
    if (t && t.length < 120) parts.push(t);
  }
  return parts.join('|');
}
"""


async def _dump(page, label: str, counter: int):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ts = int(time.time())
    try:
        data = await page.evaluate(DOM_SCRAPE_JS)
    except Exception as e:
        print(f"  (dump failed: {e})")
        return
    base = OUT_DIR / f"watch_{counter:02d}_{label}_{ts}"
    try:
        await page.screenshot(path=str(base.with_suffix(".png")), full_page=True)
    except Exception:
        pass
    base.with_suffix(".json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  → dump #{counter}: {base.with_suffix('.json')}")
    print(f"     inputs={len(data['inputs'])} textareas={len(data['textareas'])} "
          f"buttons={len(data['buttons'])} reactSelects={len(data['reactSelects'])} "
          f"tabs={len(data['tabs'])} headings={len(data['headings'])}")


def _label_for_sig(sig: str) -> str:
    # Pull a short readable label from the signature for the filename.
    for key in ("Overview", "Pricing", "Description", "Requirements", "Gallery", "Publish"):
        if key in sig:
            return key.lower()
    if "/manage_gigs" in sig and "/new" not in sig:
        return "manage_gigs"
    return "page"


async def _run():
    from playwright.async_api import async_playwright

    if not session_store.load(ACCOUNT_ID):
        raise SystemExit("No session. Run capture_fiverr_session.py.")
    uname = os.environ.get("BOT11_FIVERR_USERNAME", "").strip()
    if not uname:
        raise SystemExit("BOT11_FIVERR_USERNAME missing.")

    url = f"https://www.fiverr.com/users/{uname}/manage_gigs/new"

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir=str(PROFILE_DIR),
            channel="chrome",
            headless=False,
            viewport={"width": 1440, "height": 900},
            args=["--disable-blink-features=AutomationControlled"],
        )
        await context.add_init_script("Object.defineProperty(navigator,'webdriver',{get:()=>undefined});")
        restored = list(context.pages)
        page = await context.new_page()
        for pg in restored:
            try: await pg.close()
            except Exception: pass

        await page.goto(url, wait_until="domcontentloaded")
        await page.wait_for_timeout(2500)

        print("\n── WATCH MODE ──")
        print("Chrome opened on Create Gig. Do the Press & Hold if asked, then")
        print("fill the wizard manually. I'll dump the DOM on every step change.")
        print("Close the Chrome window to exit.\n")

        counter = 0
        last_sig = ""
        quiet_ticks = 0  # polls where nothing changed — wait for settle before dumping

        while True:
            # Detect closed window.
            if page.is_closed() or not context.pages:
                print("\n✓ Window closed — exiting.")
                break
            try:
                sig = await page.evaluate(SIG_JS)
            except Exception:
                # Page navigating; try again next tick.
                await asyncio.sleep(POLL_SEC)
                continue
            sig_hash = hashlib.md5(sig.encode("utf-8", errors="ignore")).hexdigest()
            if sig_hash != last_sig:
                last_sig = sig_hash
                quiet_ticks = 0
                # Wait one more cycle so React finishes rendering before we dump.
            else:
                quiet_ticks += 1
                # After ~5s of no change, snapshot (only once per stable state).
                if quiet_ticks == 2:
                    counter += 1
                    label = _label_for_sig(sig)
                    print(f"[{time.strftime('%H:%M:%S')}] state settled — {label}")
                    await _dump(page, label, counter)
            await asyncio.sleep(POLL_SEC)

        try:
            await context.close()
        except Exception:
            pass


if __name__ == "__main__":
    try:
        asyncio.run(_run())
    except KeyboardInterrupt:
        print("\nInterrupted.")
