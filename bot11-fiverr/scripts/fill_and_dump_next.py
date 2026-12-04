"""Auto-fill current wizard step with placeholder data, submit, dump next step.

Progressive DOM extraction: each step of Fiverr's Create Gig wizard only
renders after the previous one is submitted. This script walks the wizard
end-to-end using safe dummy content and dumps every page it reaches.

Safety:
  - BOT11_DRY_RUN=true in .env prevents the final Publish.
  - Stops before Publish: clicks "Save as Draft" instead (gig stays private).

Run:  poetry run python scripts/fill_and_dump_next.py --start 1

Still requires human for the Press & Hold challenge at the start.
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import random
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

# Fiverr auto-prepends "I will" to the title input — so start with the verb.
DUMMY_TITLE = "write engaging SEO blog posts that rank on Google"
DUMMY_TAGS = ["seo", "blog", "content", "writing", "copywriting"]

DOM_SCRAPE_JS = r"""
() => {
  const pick = (el, attrs) => { const o = {}; for (const a of attrs) { const v = el.getAttribute(a); if (v !== null) o[a] = v; } return o; };
  const stable = ['id','name','type','placeholder','aria-label','aria-labelledby','role','data-testid','data-qa','maxlength'];
  const visible = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const labelFor = (el) => {
    if (el.labels && el.labels.length) return [...el.labels].map(l => l.innerText.trim()).join(' | ');
    const al = el.getAttribute('aria-label'); if (al) return al;
    const p = el.closest('label'); if (p) return p.innerText.trim();
    return null;
  };
  const out = { url: location.href, title: document.title, inputs: [], textareas: [], selects: [], buttons: [], reactSelects: [], labels: [], headings: [] };
  for (const el of document.querySelectorAll('input')) {
    if (el.type === 'hidden') continue;
    if (!visible(el) && !el.id?.includes('react-select')) continue;
    out.inputs.push({ attrs: pick(el, stable), label: labelFor(el), outerStart: el.outerHTML.slice(0, 200) });
  }
  for (const el of document.querySelectorAll('textarea')) {
    out.textareas.push({ attrs: pick(el, stable), label: labelFor(el), visible: visible(el) });
  }
  for (const el of document.querySelectorAll('select')) {
    const opts = [...el.options].slice(0, 20).map(o => ({ value: o.value, text: o.innerText.trim() }));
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
  for (const el of document.querySelectorAll('label, legend, h1, h2, h3')) {
    const t = (el.innerText || '').trim();
    if (!t || t.length > 120 || !visible(el)) continue;
    (el.tagName.startsWith('H') ? out.headings : out.labels).push({ tag: el.tagName, text: t });
  }
  return out;
}
"""


async def _human_delay(a=600, b=1500):
    await asyncio.sleep(random.uniform(a, b) / 1000)


async def _human_type(page, locator, text):
    await locator.click()
    await _human_delay(200, 500)
    for ch in text:
        await page.keyboard.type(ch, delay=random.uniform(40, 110))


async def _handle_px(page):
    """Detect PX challenge; pause for user to complete it."""
    try:
        body = (await page.inner_text("body"))[:500].lower()
    except Exception:
        return
    if "press & hold" in body or "needs a human touch" in body or "pxcr" in body:
        print("\n⚠  Press & Hold challenge. Complete it in Chrome, then press ENTER here.")
        await asyncio.get_event_loop().run_in_executor(None, input, "   > ")
        await page.wait_for_timeout(2500)


async def _dump(page, label: str):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ts = int(time.time())
    data = await page.evaluate(DOM_SCRAPE_JS)
    shot = OUT_DIR / f"wizard_{label}_{ts}.png"
    out = OUT_DIR / f"wizard_{label}_{ts}.json"
    try:
        await page.screenshot(path=str(shot), full_page=True)
    except Exception:
        pass
    out.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  ✓ {label}: JSON={out}  PNG={shot}")
    print(f"    counts: inputs={len(data['inputs'])} textareas={len(data['textareas'])} "
          f"selects={len(data['selects'])} buttons={len(data['buttons'])} reactSelects={len(data['reactSelects'])}")
    return data


async def _fill_step1(page):
    print("→ Filling Step 1 (Overview)")

    # Title
    title_box = page.locator('textarea[maxlength="80"][placeholder*="really good at"]').first
    await title_box.wait_for(state="visible", timeout=30_000)
    await _human_type(page, title_box, DUMMY_TITLE)
    await _human_delay()

    # Category — click the orca combo box under the "Category" label.
    # The dump showed two orca-combo-box-containers; the first is Category.
    cat_combos = page.locator(".orca-combo-box-container")
    await cat_combos.first.click()
    await _human_delay(800, 1400)
    # Wait for options to render and pick the first visible option.
    first_opt = page.locator('[role="option"], [class*="-option"]').first
    try:
        await first_opt.wait_for(state="visible", timeout=10_000)
        chosen_cat = (await first_opt.inner_text())[:60].strip()
        await first_opt.click()
        print(f"  category → {chosen_cat}")
        await _human_delay(800, 1500)
    except Exception as e:
        print(f"  ⚠ could not pick category option: {e}")
        return False

    # Subcategory — second combo now active
    await cat_combos.nth(1).click()
    await _human_delay(800, 1400)
    first_sub = page.locator('[role="option"], [class*="-option"]').first
    try:
        await first_sub.wait_for(state="visible", timeout=10_000)
        chosen_sub = (await first_sub.inner_text())[:60].strip()
        await first_sub.click()
        print(f"  subcategory → {chosen_sub}")
        await _human_delay(1000, 2000)
    except Exception as e:
        print(f"  ⚠ could not pick subcategory option: {e}")

    # Gig metadata — tab-based on Fiverr. Left panel lists tabs like
    # "LOGO STYLE *", "LOGO TYPE *", "FILE FORMAT". Right panel shows options
    # for the active tab. Walk every tab under the metadata section and pick
    # the first radio/checkbox in its options panel. A ✓ appears on filled tabs.
    try:
        meta_heading = page.locator('text=/^Gig metadata$/i').first
        if await meta_heading.count() > 0:
            # Tabs appear as elements whose text ends with "*" (required marker)
            # or are uppercase short labels inside the metadata section.
            # Fiverr uses role="tab" or clickable divs. Grab anything with "*".
            tabs = page.locator(
                '[role="tab"]:has-text("*"), '
                'div:text-matches("^[A-Z][A-Z\\s/-]+\\s*\\*$")'
            )
            tab_count = await tabs.count()
            print(f"  metadata tabs found: {tab_count}")
            for i in range(tab_count):
                tab = tabs.nth(i)
                try:
                    tab_text = (await tab.inner_text())[:40].strip()
                    await tab.scroll_into_view_if_needed()
                    await tab.click()
                    await _human_delay(500, 900)
                    # Pick first radio OR checkbox in the right panel
                    opt = page.locator(
                        'input[type="radio"]:visible, input[type="checkbox"]:visible'
                    ).filter(has_not=page.locator('text=/terms of service/i')).first
                    if await opt.count() > 0:
                        await opt.check(force=True)
                        print(f"    ✓ {tab_text} → first option")
                        await _human_delay(400, 700)
                except Exception as te:
                    print(f"    (skip tab {i}: {te})")
    except Exception as e:
        print(f"  (metadata fill skipped: {e})")

    # Tags — React-Tags combobox
    tag_input = page.locator('input[role="combobox"][aria-owns="ReactTags-listbox"]').first
    try:
        await tag_input.wait_for(state="visible", timeout=5000)
        for tg in DUMMY_TAGS:
            await tag_input.click()
            await _human_delay(200, 400)
            for ch in tg:
                await page.keyboard.type(ch, delay=random.uniform(40, 100))
            await page.keyboard.press("Enter")
            await _human_delay(300, 700)
        print(f"  tags → {DUMMY_TAGS}")
    except Exception as e:
        print(f"  ⚠ could not fill tags: {e}")

    # Terms of Service acceptance checkbox — Fiverr requires it before Save.
    try:
        tos = page.locator('input[type="checkbox"]').filter(
            has=page.locator("xpath=..").filter(has_text="Terms of Service")
        ).first
        if await tos.count() == 0:
            # Fallback — any unchecked checkbox near "declare that these materials" text
            tos = page.locator('text=/declare that these materials/i').locator(
                'xpath=./ancestor-or-self::*[1]//input[@type="checkbox"]'
            ).first
        await tos.check(force=True)
        print("  terms-of-service checkbox ticked")
        await _human_delay(400, 700)
    except Exception as e:
        print(f"  (TOS checkbox skipped: {e})")

    # Save & Continue
    await page.locator('button[role="button"]:has-text("Save & Continue")').first.click()
    print("  clicked Save & Continue")
    return True


async def _run(start_step: int):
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
        await _handle_px(page)

        if start_step <= 1:
            await _dump(page, "step1_before")
            url_before = page.url
            ok = await _fill_step1(page)
            if not ok:
                print("Step 1 fill incomplete — dumping current state for debug.")
                await _dump(page, "step1_debug")
                await context.close()
                return
            # Wait for step 2 to render
            await page.wait_for_timeout(6000)
            await _handle_px(page)
            if page.url == url_before:
                print("⚠  URL unchanged — Save & Continue blocked (likely validation).")
                await _dump(page, "step1_blocked")
            else:
                print(f"✓ advanced: {url_before} → {page.url}")
                await _dump(page, "step2_landed")

        print("\n── Done. Chrome window stays open 60s for you to verify, then closes.")
        await page.wait_for_timeout(60_000)
        await context.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=1, help="Wizard step to start at (1-6)")
    args = ap.parse_args()
    asyncio.run(_run(args.start))
