"""A.2 acceptance for live document editor localization and state preservation."""
import os
import tempfile
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
WIDTHS = [320, 375, 390, 430, 768, 1024, 1440, 1920]
LOCALES = ["en", "fi", "et", "sv", "nb", "da", "de", "es", "tr", "fr", "it", "nl", "pl", "pt-PT", "pt-BR", "uk", "cs", "sk", "hu", "ro", "el", "lt", "lv"]
VISUAL_LOCALES = ["en", "fi", "et", "de", "el", "uk"]
KINDS = ["invoice", "quote", "receipt", "credit", "payslip"]
NATURAL_IDENTICAL = {
    ("ro", "Card"),  # Romanian payment-card noun is also “card”; expected-label checks still apply.
    ("fr", "Signature"), ("nl", "Percentage (%)"),
    ("es", "Subtotal"), ("pt-PT", "Subtotal"), ("pt-BR", "Subtotal"), ("ro", "Subtotal"), ("nl", "Website"),
}


def launch_options():
    options = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"):
        options["executable_path"] = os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists():
        options["executable_path"] = str(EDGE)
    return options


def snapshot(page):
    return page.evaluate("""async () => {
      const m = await import('./tests/reviewed_i18n_lookup.mjs');
      const root = document.querySelector('#page-content');
      if (!root || !root.querySelector('.editor-layout')) throw new Error('Document editor is not rendered');
      const out = [];
      const ignored = '[data-no-i18n],[data-document-content],[data-interface-language]';
      const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
      while (walker.nextNode()) {
        const node = walker.currentNode, parent = node.parentElement, value = (node.nodeValue || '').trim();
        if (!value || parent.closest(ignored) || parent.closest('input,textarea,select,option')) continue;
        if (/^[Â·â€”â€“.,;:!?]+$/.test(value)) continue;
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
    }""")


def expected(page, source, locale):
    return page.evaluate("""async ({source, locale}) => {
      const m = await import('./tests/reviewed_i18n_lookup.mjs');
      const resolve = value => String(value).replace(/Page (\d+) of (\d+)/g, (_, page, total) => m.t('Page {page} of {total}', locale, {page, total}));
      return source.map(row => row[0] === 'option'
        ? ['option', row[1], m.t(row[1], locale)]
        : row[0] === 'attr'
          ? ['attr', row[1], resolve(m.t(row[2], locale))]
          : ['text', resolve(m.t(row[1], locale))]);
    }""", {"source": source, "locale": locale})


def unresolved(page, rows, locale):
    return page.evaluate("""async ({rows, locale, natural}) => {
      const m = await import('./tests/reviewed_i18n_lookup.mjs'); const misses = [], regionCodes = {Finland:'FI',Germany:'DE',Estonia:'EE',Netherlands:'NL',Sweden:'SE'}, display = new Intl.DisplayNames([m.LANGUAGES.find(x=>x.code===locale)?.locale||locale], {type:'region'});
      for (const row of rows) {
        const key = row[0] === 'option' ? row[1] : row[0] === 'attr' ? row[2] : row[1];
        if (locale === 'en') continue;
        if (/^[\p{P}\p{S}\uFFFD]+$/u.test(key) || /^\d{4}-\d{2}-\d{2}$/u.test(key)) continue; // glyphs and literal dates are locale-neutral values.
        if (regionCodes[key] && display.of(regionCodes[key]) === key) continue; // native region labels may be spelled identically.
        const page = String(key).match(/Page (\d+) of (\d+)/);
        if (page) { if (m.t('Page {page} of {total}', locale, {page:page[1],total:page[2]}) === 'Page {page} of {total}') misses.push(key); continue; }
        if (m.t(key, locale) === key && !natural.includes(locale + '|' + key)) misses.push(key);
      }
      return [...new Set(misses)];
    }""", {"rows": rows, "locale": locale, "natural": [f"{l}|{k}" for l, k in NATURAL_IDENTICAL]})


with sync_playwright() as p:
    browser = p.chromium.launch(**launch_options())
    context = browser.new_context(viewport={"width": 1440, "height": 1050}, reduced_motion="reduce", accept_downloads=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(BASE, wait_until="networkidle")
    page.wait_for_selector(".landing h1")
    page.evaluate("location.hash='#/signin'")
    page.wait_for_selector("[data-action='open-demo'][data-plan='entrepreneur']")
    reveal_control(page.locator("[data-action='open-demo'][data-plan='entrepreneur']")).click()
    page.wait_for_selector("#page-content")
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    locales = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.LANGUAGES.map(x=>x.code)}")
    assert locales == LOCALES, f"Unexpected locale set: {locales}"
    initial_keys = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.A2_EDITOR_KEYS}")
    for locale in LOCALES:
        missing = page.evaluate("async l=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.A2_EDITOR_KEYS.filter(k=>l!=='en'&&m.t(k,l)===k)}", locale)
        unexpected = [key for key in missing if (locale, key) not in NATURAL_IDENTICAL]
        assert not unexpected, f"Untranslated A.2 catalog entries for {locale}: {unexpected}"

    screenshots = Path(tempfile.mkdtemp(prefix="invoicepico-a2-visual-"))
    route_states = {}
    for kind in KINDS:
        page.evaluate("location.hash='#/app/documents'")
        page.wait_for_timeout(120)
        action = page.locator(f"button[data-action='new-doc'][data-kind='{kind}']").first
        assert action.count() >= 1, f"Missing create action for {kind}"
        reveal_control(action).click()
        page.wait_for_selector(".editor-layout")
        reveal_control(page.locator("[data-interface-language]").first).select_option("en")
        page.wait_for_timeout(25)
        route = page.evaluate("location.hash")
        baseline = snapshot(page)
        assert baseline, f"No editor controls captured for {kind}"
        for locale in LOCALES:
            reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
            page.wait_for_timeout(18)
            actual = snapshot(page)
            target = expected(page, baseline, locale)
            assert actual == target, f"{kind} DOM translation mismatch in {locale}: {[(a,b) for a,b in zip(actual,target) if a!=b][:6]}"
            missing = unresolved(page, baseline, locale)
            assert not missing, f"{kind} has untranslated UI in {locale}: {missing}"
            assert page.evaluate("location.hash") == route, f"Language change navigated away from {kind} in {locale}"
            if locale in VISUAL_LOCALES:
                page.set_viewport_size({"width": 390, "height": 844})
                page.screenshot(path=str(screenshots / f"{kind}-{locale}.png"), full_page=True)
                page.set_viewport_size({"width": 1440, "height": 1050})
        route_states[kind] = route

    # Dynamic editor rows are re-rendered after actions and must keep their selected locale.
    for kind in KINDS:
        page.evaluate("r=>location.hash=r", route_states[kind])
        page.wait_for_selector(".editor-layout")
        reveal_control(page.locator("[data-interface-language]").first).select_option("de")
        page.set_viewport_size({"width": 390, "height": 844})
        preview_toggle = page.locator("[data-action='toggle-preview']")
        assert preview_toggle.is_visible()
        reveal_control(preview_toggle).click()
        hide_de = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Hide preview','de')}")
        assert hide_de in preview_toggle.inner_text()
        assert "mobile-open" in page.locator("#preview-panel").get_attribute("class")
        reveal_control(preview_toggle).click()
        show_de = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Show preview','de')}")
        assert show_de in preview_toggle.inner_text()
        page.set_viewport_size({"width": 1440, "height": 1050})
        if kind == "payslip":
            count = page.locator("[data-paygroup='earnings'][data-payfield='description']").count()
            reveal_control(page.locator("[data-action='add-payline'][data-group='earnings']")).click()
            page.wait_for_timeout(80)
            assert page.locator("[data-paygroup='earnings'][data-payfield='description']").count() == count + 1
            assert page.locator("[data-interface-language]").first.input_value() == "de"
            assert page.locator("[data-action='add-payline'][data-group='earnings']").inner_text().strip().endswith(page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Add earnings','de')}") )
            reveal_control(page.locator(f"[data-action='remove-payline'][data-group='earnings'][data-index='{count}']")).click()
        else:
            count = page.locator(".line-editor-row").count()
            reveal_control(page.locator("[data-action='add-line']")).click()
            page.wait_for_timeout(80)
            assert page.locator(".line-editor-row").count() == count + 1
            assert page.locator("[data-interface-language]").first.input_value() == "de"
            add_item_de = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Add item','de')}")
            assert add_item_de in page.locator("[data-action='add-line']").inner_text()
            reveal_control(page.locator(f"[data-action='remove-line'][data-index='{count}']")).click()
        page.wait_for_timeout(80)

    # Exercise language and data independence on each editor, with extra line and customer coverage on invoices.
    for kind in KINDS:
        page.evaluate("r=>location.hash=r", route_states[kind])
        page.wait_for_selector(".editor-layout")
        reveal_control(page.locator("[data-interface-language]").first).select_option("en")
        number = page.locator("[data-doc-field='number']")
        reveal_control(number).fill(f"A2-{kind.upper()}-UNSAVED")
        if kind == "payslip":
            reveal_control(page.locator("[data-doc-field='employeeName']")).fill("Untranslated Person")
            reveal_control(page.locator("[data-doc-field='employeeId']")).fill("STAFF-23")
            reveal_control(page.locator("[data-paygroup='earnings'][data-payfield='description']").first).fill("Base earnings")
            reveal_control(page.locator("[data-paygroup='earnings'][data-payfield='amount']").first).fill("1250.75")
            reveal_control(page.locator("[data-paygroup='deductions'][data-payfield='description']").first).fill("Withholding")
            reveal_control(page.locator("[data-paygroup='deductions'][data-payfield='amount']").first).fill("110.25")
        else:
            if kind == "invoice":
                picker = page.locator("[data-client-picker]")
                client_option = picker.locator("option").nth(1).get_attribute("value")
                reveal_control(picker).select_option(client_option)
                page.wait_for_selector("[data-line='0'][data-lfield='description']")
            reveal_control(page.locator("[data-client-field='name']")).fill("Example Customer A2")
            reveal_control(page.locator("[data-line='0'][data-lfield='description']")).fill("Unsaved service line")
            reveal_control(page.locator("[data-line='0'][data-lfield='quantity']")).fill("2.5")
            reveal_control(page.locator("[data-line='0'][data-lfield='price']")).fill("84.20")
            reveal_control(page.locator("[data-line='0'][data-lfield='taxRate']")).fill("25.5")
            reveal_control(page.locator("[data-line='0'][data-lfield='discount']")).fill("7")
            reveal_control(page.locator("[data-doc-field='notes']")).fill("Keep this exact note through language changes.")
            if kind == "invoice":
                reveal_control(page.locator("[data-action='add-line']")).click()
                page.wait_for_timeout(80)
                reveal_control(page.locator("[data-line='1'][data-lfield='description']")).fill("Second unsaved line")
                reveal_control(page.locator("[data-line='1'][data-lfield='quantity']")).fill("3")
                reveal_control(page.locator("[data-line='1'][data-lfield='price']")).fill("15.10")
            reveal_control(page.locator("[data-doc-field='discountType']")).select_option("fixed")
            reveal_control(page.locator("[data-doc-field='discountValue']")).fill("5")
        document_language = page.locator("[data-doc-field='documentLanguage']")
        reveal_control(document_language).select_option("de")
        page.wait_for_timeout(600)
        preview_canvas = page.locator("[data-preview-canvas='editor']")
        assert preview_canvas.count() == 1, f"{kind} A4 preview canvas is missing"
        preview_pixels = preview_canvas.evaluate("canvas=>canvas.toDataURL()")
        assert preview_pixels.startswith("data:image/png"), f"{kind} A4 preview was not rendered"
        if kind != "payslip":
            assert page.locator("#document-language").input_value() == "de", f"{kind} Document Language was not selected"
        fields_before = page.locator(".editor-form input:not([type='checkbox']):not([type='file']),.editor-form textarea").evaluate_all("els=>els.map(e=>[e.getAttribute('data-doc-field')||e.getAttribute('data-client-field')||e.getAttribute('data-line')||e.getAttribute('data-payfield'),e.value])")
        totals_before = page.locator("#editor-totals").inner_text()
        customer_before = page.locator("[data-client-picker]").input_value() if kind == "invoice" else None
        signature_before = page.locator("[data-signature-field='size']").input_value() if kind != "payslip" and page.locator("[data-signature-field='size']").count() else None
        signature_paths_before = 0
        if kind == "invoice":
            canvas = page.locator(".signature-canvas")
            reveal_control(canvas).scroll_into_view_if_needed()
            box = canvas.bounding_box()
            assert box
            page.mouse.move(box["x"] + 20, box["y"] + 35)
            page.mouse.down()
            page.mouse.move(box["x"] + 90, box["y"] + 54, steps=4)
            page.mouse.move(box["x"] + 160, box["y"] + 30, steps=4)
            page.mouse.up()
            reveal_control(page.locator("[data-signature-field='enabled']")).check()
            reveal_control(page.locator("[data-signature-field='size']")).select_option("large")
            signature_before = "large"
            signature_paths_before = page.locator(".signature-live-preview svg path").count()
            assert signature_paths_before == 1, "Signature stroke was not captured"
        selects_before = page.locator(".editor-form select").evaluate_all("els=>els.map(e=>[e.dataset.docField||e.dataset.clientPicker!==undefined?'control':e.id,e.value])")
        current_route = page.evaluate("location.hash")
        for locale in ["fi", "et", "uk", "en"]:
            reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
            assert page.evaluate("location.hash") == current_route, f"Route changed while switching {kind} to {locale}"
            assert page.locator("[data-doc-field='documentLanguage']").input_value() == "de", f"Document Language changed with Interface Language in {kind}"
            fields_after = page.locator(".editor-form input:not([type='checkbox']):not([type='file']),.editor-form textarea").evaluate_all("els=>els.map(e=>[e.getAttribute('data-doc-field')||e.getAttribute('data-client-field')||e.getAttribute('data-line')||e.getAttribute('data-payfield'),e.value])")
            selects_after = page.locator(".editor-form select").evaluate_all("els=>els.map(e=>[e.dataset.docField||e.dataset.clientPicker!==undefined?'control':e.id,e.value])")
            assert fields_after == fields_before, f"Unsaved values changed for {kind} at {locale}"
            assert selects_after == selects_before, f"Selected values changed for {kind} at {locale}: {selects_before} => {selects_after}"
            assert page.locator("#editor-totals").inner_text() == totals_before, f"Calculated totals changed for {kind} at {locale}"
            if customer_before is not None:
                assert page.locator("[data-client-picker]").input_value() == customer_before
            if signature_before is not None:
                assert page.locator("[data-signature-field='size']").input_value() == signature_before
            if kind == "invoice":
                assert page.locator("[data-signature-field='enabled']").is_checked()
                assert page.locator(".signature-live-preview svg path").count() == signature_paths_before

    # Validation text and native confirmation use the current interface language.
    page.evaluate("r=>location.hash=r", route_states["invoice"])
    page.wait_for_function("route=>location.hash===route", arg=route_states["invoice"])
    page.wait_for_timeout(120)
    page.wait_for_selector(".editor-layout")
    assert page.locator(".page-head h1").inner_text().strip() == "Invoice"
    reveal_control(page.locator("[data-interface-language]").first).select_option("fi")
    number = page.locator("[data-doc-field='number']")
    reveal_control(number).fill("")
    reveal_control(page.locator("[data-action='download-pdf']").last).click()
    toast = page.locator(".toast")
    reveal_control(toast).wait_for(state="visible", timeout=3000)
    assert toast.count() == 1
    error_fi = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Enter a document number.','fi')}")
    assert error_fi in toast.inner_text(), "Document validation toast did not follow Interface Language"
    reveal_control(number).fill("A2-INVOICE-UNSAVED")
    dialog_messages = []
    page.once("dialog", lambda dialog: (dialog_messages.append(dialog.message), dialog.dismiss()))
    reveal_control(page.locator("[data-action='delete-doc']")).click()
    assert dialog_messages, "Document delete confirmation did not open"
    expected_dialog = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Permanently delete this document from this browser? This cannot be undone without a backup.','fi')}")
    assert dialog_messages[0] == expected_dialog, "Document confirmation did not follow Interface Language"

    # PDF generation stays available with a localized preview, and keeps the entered amounts intact.
    reveal_control(page.locator("[data-client-field='name']")).fill("Example Customer A2")
    reveal_control(page.locator("[data-line='0'][data-lfield='description']")).fill("PDF smoke line")
    reveal_control(page.locator("[data-doc-field='issueDate']")).fill("2026-12-09")
    with page.expect_download(timeout=30000) as download_info:
        reveal_control(page.locator("[data-action='download-pdf']").last).click()
    download = download_info.value
    pdf_path = Path(tempfile.gettempdir()) / download.suggested_filename
    download.save_as(pdf_path)
    assert pdf_path.exists() and pdf_path.stat().st_size > 2000, "PDF export did not create a usable document"
    assert not errors, f"Browser runtime errors: {errors}"

    # Check every editor at every requested width, in six representative locales.
    for kind in KINDS:
        page.evaluate("r=>location.hash=r", route_states[kind])
        page.wait_for_selector(".editor-layout")
        for locale in VISUAL_LOCALES:
            reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
            for width in WIDTHS:
                page.set_viewport_size({"width": width, "height": 900})
                page.wait_for_timeout(40)
                overflow = page.evaluate("""()=>({inner:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')].map(e=>{const r=e.getBoundingClientRect();return {tag:e.tagName,id:e.id,cls:String(e.className||'').slice(0,70),text:(e.innerText||'').trim().slice(0,50),left:r.left,right:r.right,scroll:e.scrollWidth,client:e.clientWidth}}).filter(x=>x.right>innerWidth+1&&x.scroll>x.client+1).slice(0,12)})""")
                assert overflow["scroll"] <= overflow["inner"] + 1, f"{kind}/{locale} horizontal overflow at {width}px: {overflow}"
                for button in page.locator(".page-head .page-actions button:visible").all():
                    box = button.bounding_box()
                    assert box and box["x"] >= 0 and box["x"] + box["width"] <= width + 1, f"{kind}/{locale} clipped editor action at {width}px"
    print(f"A.2 browser acceptance passed: {len(LOCALES)} locales, {len(KINDS)} editors, 8 widths; visual captures in {screenshots}")
    print(f"Interface and document language remain independent; unsaved form state and totals preserved; PDF {download.suggested_filename} ({pdf_path.stat().st_size} bytes).")
    browser.close()
