"""A.3.1 browser acceptance for documents, contacts, catalog, and smart scan."""
import os
import tempfile
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
LOCALES = ["en", "fi", "et", "sv", "nb", "da", "de", "es", "tr", "fr", "it", "nl", "pl", "pt-PT", "pt-BR", "uk", "cs", "sk", "hu", "ro", "el", "lt", "lv"]
VISUAL_LOCALES = ["en", "fi", "et", "de", "el", "uk"]
WIDTHS = [320, 375, 390, 430, 768, 1024, 1440, 1920]
NATURAL_IDENTICAL = {("fr", "Client"), ("fr", "Clients"), ("fr", "Email"), ("fr", "Documents"), ("fr", "Actions"), ("nl", "Email"), ("ro", "Document"), ("ro", "Client")}
# Same precise reviewed pair as the catalog check below and the global gate.
NATURAL_IDENTICAL.add(("sv", "Status"))
UNTRANSLATED = []
ROUTES = {
    "documents": "Documents",
    "clients": "Customers",
    "catalog": "Items & services",
    "scan": "Scan & import",
}


def launch_options():
    options = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"):
        options["executable_path"] = os.environ["INVOICEPICO_BROWSER"]
    return options


def discard_dirty_modal(page):
    expected=page.evaluate("async()=> (await import('./tests/reviewed_i18n_lookup.mjs')).t('Leave this page with unsaved changes?',document.documentElement.lang)")
    messages=[]
    page.once('dialog',lambda dialog:(messages.append(dialog.message),dialog.accept()))
    reveal_control(page.locator("[data-action='close-modal']")).click()
    assert messages==[expected], 'Unsaved modal discard confirmation was missing or untranslated'
    assert page.locator('#modal-root .modal').count()==0


def snapshot(page, root):
    return page.evaluate("""rootSelector => {
      const root = document.querySelector(rootSelector);
      if (!root) throw new Error('Missing localization snapshot root ' + rootSelector);
      const out = [], ignored = '[data-no-i18n],[data-document-content],[data-interface-language]';
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const node = walker.currentNode, parent = node.parentElement, value = (node.nodeValue || '').trim();
        if (!value || parent.closest(ignored) || parent.closest('input,textarea,select,option')) continue;
        const keyed = parent.closest('[data-i18n-key]');
        if (keyed) {
          if (parent === keyed) out.push(['key', keyed.dataset.i18nKey, keyed.dataset.i18nCount ?? null, keyed.textContent.trim()]);
          continue;
        }
        // The document customer column is rendered from stable key Client.
        // Its reviewed EN value now matches the separate Customer key, whose
        // other-locale values are intentionally unchanged. Record source context
        // without changing DOM bindings or accepting alternate actual outputs.
        if (parent.matches('table.data-table thead th:nth-child(2)')) {
          out.push(['key', 'Client', null, value]); continue;
        }
        if (/^[·—–.,;:!?]+$/.test(value)) continue;
        out.push(['text', value]);
      }
      for (const element of root.querySelectorAll('*')) {
        if (element.closest(ignored)) continue;
        for (const name of ['aria-label', 'title', 'placeholder']) {
          const value = element.getAttribute(name);
          if (value) out.push(['attr', name, value]);
        }
        if (element.matches('option[data-i18n-option]'))
          out.push(['option', element.dataset.i18nOption, element.textContent.trim()]);
      }
      return out;
    }""", root)


def expected(page, rows, locale):
    return page.evaluate("""async ({rows, locale}) => {
      const m = await import('./tests/reviewed_i18n_lookup.mjs');
      return rows.map(row => {
        if (row[0] === 'key') return ['key', row[1], row[2], m.t(row[1], locale, row[2] === null ? {} : {count: row[2]})];
        if (row[0] === 'attr') return ['attr', row[1], m.t(row[2], locale)];
        if (row[0] === 'option') return ['option', row[1], m.t(row[1], locale)];
        return ['text', m.t(row[1], locale)];
      });
    }""", {"rows": rows, "locale": locale})


def assert_translated(page, rows, root, locale, where):
    expected_rows = expected(page, rows, locale)
    actual_rows = snapshot(page, root)
    assert len(actual_rows) == len(expected_rows), f"{where}/{locale}: snapshot length changed"
    differences = [(a, e) for a, e in zip(actual_rows, expected_rows) if a != e]
    assert not differences, f"{where}/{locale}: rendered localization mismatch: {differences[:6]}"
    if locale != "en":
        missing = page.evaluate("""async ({rows, locale, natural}) => {
          const m=await import('./tests/reviewed_i18n_lookup.mjs'); const unresolved=[];
          for(const row of rows){const key=row[0]==='key'||row[0]==='option'?row[1]:row[0]==='attr'?row[2]:row[1];if(['NO','LU'].includes(key))continue;if(m.t(key,locale)===key&&!natural.includes(locale+'|'+key))unresolved.push(key)}
          return [...new Set(unresolved)];
        }""", {"rows": rows, "locale": locale, "natural": [f"{l}|{k}" for l,k in NATURAL_IDENTICAL]})
        UNTRANSLATED.extend((where, locale, key) for key in missing)


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(**launch_options())
    print("A3.1 acceptance: browser launched", flush=True)
    context = browser.new_context(viewport={"width": 1440, "height": 1050}, reduced_motion="reduce")
    page = context.new_page()
    page.set_default_timeout(10000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(BASE, wait_until="domcontentloaded")
    page.wait_for_selector(".landing h1")
    page.evaluate("location.hash='#/signin'")
    page.wait_for_selector("[data-action='open-demo'][data-plan='entrepreneur']")
    reveal_control(page.locator("[data-action='open-demo'][data-plan='entrepreneur']")).click(no_wait_after=True)
    page.wait_for_function("location.hash.startsWith('#/app/')")
    page.wait_for_selector("main#page-content")
    print("A3.1 acceptance: workspace ready", flush=True)
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    assert page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.LANGUAGES.map(x=>x.code)}") == LOCALES
    key_count = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.A3_1_KEYS.length}")
    assert key_count == 96, f"Expected 96 A.3.1 keys, found {key_count}"
    for locale in LOCALES:
        # Swedish Status is the reviewed native noun, legitimately spelled as
        # in English. Keep the existing copied-source check for every other pair.
        missing = page.evaluate("async l=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.A3_1_KEYS.filter(k=>l!=='en'&&m.t(k,l)===k&&!(l==='sv'&&k==='Status'))}", locale)
        if locale=='sv':assert page.evaluate("async()=>(await import('./src/i18n.js')).t('Status','sv')")=='Status'
        assert not missing, f"A.3.1 catalog is incomplete for {locale}: {missing}"

    source_by_route = {}
    route_hashes = {}
    for route, heading in ROUTES.items():
        print(f"A3.1 acceptance: route {route}", flush=True)
        page.evaluate("r=>location.hash='#/app/'+r", route)
        page.wait_for_function("expected=>document.querySelector('main#page-content h1')?.textContent.trim()===expected", arg=heading)
        route_hashes[route] = page.evaluate("location.hash")
        baseline = snapshot(page, "#page-content")
        assert baseline, f"{route}: no application UI captured"
        source_by_route[route] = baseline
        for locale in LOCALES:
            reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
            assert page.evaluate("location.hash") == route_hashes[route], f"{route}/{locale}: route changed"
            assert_translated(page, baseline, "#page-content", locale, route)
        reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    # Create and edit contact dialogs translate in place without touching user-entered values.
    print("A3.1 acceptance: contact dialogs", flush=True)
    page.evaluate("location.hash='#/app/clients'")
    page.wait_for_function("document.querySelector('main#page-content h1')?.textContent.trim()==='Customers'")
    reveal_control(page.locator("[data-action='open-client']").first).click()
    reveal_control(page.locator("#modal-root .modal[role='dialog']")).wait_for()
    client_modal_rows = snapshot(page, "#modal-root .modal")
    client_form = page.locator('[data-form="client"]')
    reveal_control(client_form.locator('[name="name"]')).fill("Northwind Test GmbH")
    reveal_control(client_form.locator('[name="email"]')).fill("contact@example.test")
    reveal_control(client_form.locator('[name="address"]')).fill("7 Example Street")
    client_values = page.locator('[data-form="client"] input, [data-form="client"] textarea').evaluate_all("els=>els.map(e=>[e.name,e.value])")
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        assert_translated(page, client_modal_rows, "#modal-root .modal", locale, "new-client-modal")
        assert page.locator("#modal-root .modal").is_visible()
        assert page.locator('[data-form="client"] input, [data-form="client"] textarea').evaluate_all("els=>els.map(e=>[e.name,e.value])") == client_values, f"Client modal values changed in {locale}"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    discard_dirty_modal(page)
    reveal_control(page.locator("[data-action='edit-client']").first).click()
    edit_rows = snapshot(page, "#modal-root .modal")
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        assert_translated(page, edit_rows, "#modal-root .modal", locale, "edit-client-modal")
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    reveal_control(page.locator("[data-action='close-modal']")).click()

    reveal_control(page.locator("[data-action='edit-client']").first).click()
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        expected_dialog = page.evaluate("async l=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Delete this saved contact? Existing document snapshots will remain.',l)}", locale)
        messages = []
        page.once("dialog", lambda dialog, messages=messages: (messages.append(dialog.message), dialog.dismiss()))
        reveal_control(page.locator("[data-action='delete-client']")).click()
        assert messages == [expected_dialog], f"Client confirmation was not localized in {locale}: {messages}"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    reveal_control(page.locator("[data-action='close-modal']")).click()

    # Search-created empty states remain translated after the result region is replaced.
    search = page.locator('[data-search="clients"]')
    reveal_control(search).fill("no-match-for-a3")
    assert page.locator("#client-results .empty").is_visible()
    empty_client_rows = snapshot(page, "#client-results")
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        assert_translated(page, empty_client_rows, "#client-results", locale, "client-empty-search")
        assert page.locator('[data-search="clients"]').input_value() == "no-match-for-a3"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    reveal_control(page.locator('[data-search="clients"]')).fill("")
    reveal_control(page.locator("[data-action='open-client']").first).click()
    reveal_control(page.locator('[data-form="client"] [name="name"]')).fill("Saved A3 client GmbH")
    reveal_control(page.locator("[data-interface-language]").first).select_option("fi")
    client_saved_toast = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Save contact','fi')}")
    reveal_control(page.locator('[data-form="client"] button[type="submit"]')).click()
    page.wait_for_function("expected=>document.querySelector('.toast span')?.textContent.trim()===expected", arg=client_saved_toast)
    assert page.locator('#client-results .record-card h3').filter(has_text="Saved A3 client GmbH").count() == 1, "Saving a client changed user-entered name"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    # Catalog modal fields and values are kept when switching language.
    print("A3.1 acceptance: catalog dialog", flush=True)
    page.evaluate("location.hash='#/app/catalog'")
    page.wait_for_function("document.querySelector('main#page-content h1')?.textContent.trim()==='Items & services'")
    reveal_control(page.locator("[data-action='open-item']")).click()
    reveal_control(page.locator("#modal-root .modal[role='dialog']")).wait_for()
    item_modal_rows = snapshot(page, "#modal-root .modal")
    reveal_control(page.locator('[data-form="item"] [name="name"]')).fill("Consulting block A3")
    reveal_control(page.locator('[data-form="item"] [name="description"]')).fill("User-entered line description")
    reveal_control(page.locator('[data-form="item"] [name="unit"]')).fill("hours")
    reveal_control(page.locator('[data-form="item"] [name="price"]')).fill("145.50")
    reveal_control(page.locator('[data-form="item"] [name="taxRate"]')).fill("24")
    item_values = page.locator('[data-form="item"] input, [data-form="item"] textarea').evaluate_all("els=>els.map(e=>[e.name,e.value])")
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        assert_translated(page, item_modal_rows, "#modal-root .modal", locale, "new-item-modal")
        assert page.locator('[data-form="item"] input, [data-form="item"] textarea').evaluate_all("els=>els.map(e=>[e.name,e.value])") == item_values, f"Catalog modal values changed in {locale}"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    discard_dirty_modal(page)
    reveal_control(page.locator("[data-action='edit-item']").first).click()
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        expected_dialog = page.evaluate("async l=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Delete this saved item? Existing document lines stay unchanged.',l)}", locale)
        messages = []
        page.once("dialog", lambda dialog, messages=messages: (messages.append(dialog.message), dialog.dismiss()))
        reveal_control(page.locator("[data-action='delete-item']")).click()
        assert messages == [expected_dialog], f"Catalog confirmation was not localized in {locale}: {messages}"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    reveal_control(page.locator("[data-action='close-modal']")).click()
    reveal_control(page.locator("[data-action='open-item']")).click()
    reveal_control(page.locator('[data-form="item"] [name="name"]')).fill("Saved A3 item")
    reveal_control(page.locator("[data-interface-language]").first).select_option("de")
    item_saved_toast = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Save item','de')}")
    reveal_control(page.locator('[data-form="item"] button[type="submit"]')).click()
    page.wait_for_function("expected=>document.querySelector('.toast span')?.textContent.trim()===expected", arg=item_saved_toast)
    assert page.locator('#catalog-results .record-card h3').filter(has_text="Saved A3 item").count() == 1, "Saving a catalog item changed user-entered name"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    # OCR text, recognized values, source kind, selected party, and OCR language are independent of UI locale.
    print("A3.1 acceptance: scan review", flush=True)
    page.evaluate("location.hash='#/app/scan'")
    page.wait_for_function("document.querySelector('main#page-content h1')?.textContent.trim()==='Scan & import'")
    reveal_control(page.locator('[data-ocr-language]')).select_option('de')
    reveal_control(page.locator('#scan-source-kind')).select_option('existing-invoice')
    reveal_control(page.locator('#scan-text')).fill('Invoice\nCompany: Test Muster GmbH\nEmail: scan@example.test\nTelephone: +49 30 123456\nStreet: 9 Beispielstrasse\nCity: Berlin\nCountry: Germany\nVAT: DE123456789')
    reveal_control(page.locator("[data-action='parse-scan']")).click()
    reveal_control(page.locator('#scan-result [data-form="scanned-contact"]')).wait_for()
    assert page.locator('.toast span').inner_text() == page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Review extracted contact','en')}")
    reveal_control(page.locator("[data-interface-language]").first).select_option("fi")
    assert page.locator('.toast span').inner_text() == page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Review extracted contact','fi')}")
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    reveal_control(page.locator('#scan-party')).select_option('buyer')
    reveal_control(page.locator("[data-action='reparse-scan-party']")).click()
    scan_rows = snapshot(page, "#page-content")
    original_scan_text = page.locator('#scan-text').input_value()
    original_scan_fields = page.locator('#scan-result input:not([type=checkbox]), #scan-result textarea').evaluate_all("els=>els.map(e=>[e.name,e.value])")
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        assert_translated(page, scan_rows, "#page-content", locale, "scan-review")
        assert page.locator('#scan-text').input_value() == original_scan_text, f"OCR source text changed in {locale}"
        assert page.locator('#scan-result input:not([type=checkbox]), #scan-result textarea').evaluate_all("els=>els.map(e=>[e.name,e.value])") == original_scan_fields, f"OCR review values changed in {locale}"
        assert page.locator('[data-ocr-language]').input_value() == 'de', f"OCR language followed interface language in {locale}"
        assert page.locator('#scan-source-kind').input_value() == 'existing-invoice'
        assert page.locator('#scan-party').input_value() == 'buyer'
        assert page.locator('#scan-source-kind option[data-i18n-option="Business card"]').inner_text() == page.evaluate("async l=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Business card',l)}", locale)
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    screenshots = Path(tempfile.mkdtemp(prefix="invoicepico-a3-1-visual-"))
    print("A3.1 acceptance: responsive sweep", flush=True)
    discard_messages=page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.LANGUAGES.map(l=>m.t('Leave this page with unsaved changes?',l.code))}")
    def accept_review_discard(dialog):
        assert dialog.message in discard_messages, 'Unexpected confirmation during responsive review'
        dialog.accept()
    page.on('dialog',accept_review_discard)
    page.locator(".toast").evaluate_all("els=>els.forEach(el=>el.remove())")
    for route, heading in ROUTES.items():
        page.evaluate("r=>location.hash='#/app/'+r", route)
        page.wait_for_function("expected=>document.querySelector('main#page-content h1')?.textContent.trim()===expected", arg=heading)
        for locale in VISUAL_LOCALES:
            reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
            for width in WIDTHS:
                page.set_viewport_size({"width": width, "height": 900 if width >= 768 else 844})
                # Match the existing D.1 visual harness: wait for font and native
                # control layout settlement before measuring the final viewport.
                # Keep the original one-pixel overflow assertion unchanged.
                page.evaluate("()=>document.fonts.ready")
                page.wait_for_timeout(120)
                page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
                width_overflow = page.evaluate("document.documentElement.scrollWidth > window.innerWidth + 1")
                if width_overflow:
                    offenders = page.evaluate("""() => [...document.querySelectorAll('body *')].map(e=>{const r=e.getBoundingClientRect();return {tag:e.tagName,cls:typeof e.className==='string'?e.className:'',text:(e.innerText||'').trim().slice(0,90),left:Math.round(r.left),right:Math.round(r.right),width:Math.round(r.width)}}).filter(x=>x.right>innerWidth+1&&x.width>0).sort((a,b)=>b.right-a.right).slice(0,10)""")
                    print(f"Overflow {route}/{locale} at {width}px: {offenders}", flush=True)
                    page.screenshot(path=str(screenshots / f"overflow-{route}-{locale}-{width}.png"), full_page=True)
                assert not width_overflow, f"{route}/{locale}: horizontal overflow at {width}px"
                if width == 390 or (locale == "en" and width == 1440):
                    page.screenshot(path=str(screenshots / f"{route}-{locale}-{width}.png"), full_page=True)
        reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    assert not UNTRANSLATED, f"Untranslated application-owned strings: {UNTRANSLATED}"
    assert not errors, f"Browser runtime errors: {errors}"
    print(f"A.3.1 browser localization passed: {len(LOCALES)} locales, {len(ROUTES)} routes, client/item dialogs, OCR review, 8 widths. Screenshots: {screenshots}")
    browser.close()
