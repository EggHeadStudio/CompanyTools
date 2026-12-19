"""A.3.2 rendered UI localization and responsive acceptance."""
import os
import tempfile
from pathlib import Path
from ux_controls import reveal_control, wait_for_control
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
LOCALES = ["en", "fi", "et", "sv", "nb", "da", "de", "es", "tr", "fr", "it", "nl", "pl", "pt-PT", "pt-BR", "uk", "cs", "sk", "hu", "ro", "el", "lt", "lv"]
VISUAL_LOCALES = ["en", "fi", "et", "de", "el", "uk"]
WIDTHS = [320, 375, 390, 430, 768, 1024, 1440, 1920]
ROUTES = {
    "settings": ("/app/settings", "Workspace settings"),
    "backups": ("/app/backups", "Your data. Your control."),
    "billing": ("/app/billing", "Plans & billing"),
    "help": ("/app/help", "Help & privacy"),
    "legal": ("/app/legal", "Legal & Privacy"),
    "legal-terms": ("/app/legal/terms", "Terms of Service"),
}
NATURAL_IDENTICAL_PAIRS = {("da", "Version"), ("de", "Version"), ("fr", "Version"), ("sv", "Version"), ("fr", "Compact"), ("nl", "Compact"), ("ro", "Compact"), ("de", "Modern"), ("nl", "Modern"), ("ro", "Modern"), ("sv", "Modern"), ("tr", "Modern"), ("fr", "Graphite"), ("nl", "Website"), ("et", "Bankgiro number")}
# Correct country names exposed by newly live-translated payment-profile options.
# This remains limited to the exact locale/name pairs; expected labels are still checked.
NATURAL_IDENTICAL_PAIRS.update({('da','Finland'),('nb','Finland'),('nl','Finland'),('sv','Finland'),('es','Estonia'),('it','Estonia'),('pl','Estonia'),('ro','Estonia')})
# The new complete billing paragraph translates its plan-name parameter too.
# Entrepreneur is the actual French term as well as this existing tier name.
# Keep the exact DOM target checks; this is one justified locale/key pair.
NATURAL_IDENTICAL_PAIRS.add(('fr','Entrepreneur'))
NATURAL_IDENTICAL = {
    "InvoicePico", "EggHeadStudio", "GitHub Pages", "Stripe", "Firebase", "Cloudflare",
    "IndexedDB", "PBKDF2-SHA256", "AES-256-GCM", "iCloud Drive, OneDrive or Google Drive",
    "Simple", "Advanced", "Entrepreneur", "EUR", "USD", "IBAN", "BIC", "SWIFT", "VAT",
    "ISO", "ID", "PASS", "REVIEW", "BLOCKED", "N/A", "BIC / SWIFT", "InvoicePico Violet",
    "AED", "AUD", "CAD", "CHF", "DKK", "EUR", "GBP", "INR", "JPY", "NOK", "NZD", "PLN", "SEK", "SGD", "USD", "ZAR",
}


def launch_options():
    options = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"):
        options["executable_path"] = os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists():
        options["executable_path"] = str(EDGE)
    return options


def snapshot(page, root):
    return page.evaluate("""selector => {
      const root=document.querySelector(selector); if(!root) throw new Error('Missing '+selector);
      const rows=[], ignored='[data-no-i18n],[data-document-content],[data-interface-language]',customPreview='[data-preview-page-count],[data-preview-canvas],[data-action="preview-page"],[data-action="preview-zoom"]';
      const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
      while(walker.nextNode()){
        const n=walker.currentNode,p=n.parentElement,v=(n.nodeValue||'').trim();
        if(!v||p.closest(ignored)||p.closest(customPreview)||p.closest('input,textarea,select,option,[contenteditable="true"]'))continue;
        if(p.closest('[data-i18n-key]'))continue;
        if(/^[\\u00b7\\u2013\\u2014.,;:!?/]+$/.test(v))continue;
        rows.push(['text',v]);
      }
      for(const e of root.querySelectorAll('[data-i18n-key]')){
        if(e.closest(ignored)||e.closest(customPreview))continue;
        const params={};for(const [dataKey,value] of Object.entries(e.dataset)){if(!dataKey.startsWith('i18nParam')||dataKey.endsWith('Key'))continue;const suffix=dataKey.slice(9),name=suffix.charAt(0).toLowerCase()+suffix.slice(1),sourceKey=e.dataset[`i18nParam${suffix}Key`];params[name]=sourceKey?{key:sourceKey}:value}
        rows.push(['key',e.dataset.i18nKey,e.dataset.i18nCount??null,e.textContent.trim(),params]);
      }
      for(const e of root.querySelectorAll('*')){
        if(e.closest(ignored)||e.closest(customPreview))continue;
        for(const name of ['aria-label','title','placeholder']){
          const value=e.getAttribute(name);if(value)rows.push(['attr',name,value]);
        }
        if(e.matches('option[data-country-code]'))rows.push(['country-option',e.dataset.countryCode,e.textContent.trim()]);
        else if(e.matches('option[data-i18n-option]'))rows.push(['option',e.dataset.i18nOption,e.textContent.trim()]);
      }
      return rows;
    }""", root)


def check_localized(page, rows, root, locale, where, untranslated):
    actual = snapshot(page, root)
    expected = page.evaluate("""async ({rows,locale})=>{
      const m=await import('./tests/reviewed_i18n_lookup.mjs');
      return rows.map(r=>{
        if(r[0]==='key'){const params=Object.fromEntries(Object.entries(r[4]||{}).map(([name,value])=>[name,value&&typeof value==='object'&&value.key?m.t(value.key,locale):value]));if(r[2]!==null)params.count=r[2];return ['key',r[1],r[2],m.t(r[1],locale,params),r[4]||{}]}
        if(r[0]==='attr')return ['attr',r[1],m.t(r[2],locale)];
        if(r[0]==='option')return ['option',r[1],m.t(r[1],locale)];
        if(r[0]==='country-option'){const display=new Intl.DisplayNames([m.languageByCode(locale).locale],{type:'region'});return ['country-option',r[1],display.of(r[1])||r[1]];}
        return ['text',m.t(r[1],locale)];
      });
    }""", {"rows": rows, "locale": locale})
    if len(actual)!=len(expected):
        print({'snapshotMismatch':where,'locale':locale,'actualCount':len(actual),'expectedCount':len(expected),'actualOnly':[r for r in actual if r not in expected],'expectedOnly':[r for r in expected if r not in actual]},flush=True)
    assert len(actual) == len(expected), f"{where}/{locale}: rendered snapshot row count changed"
    differences = [(a, e) for a, e in zip(actual, expected) if a != e]
    assert not differences, f"{where}/{locale}: rendered text mismatch: {differences[:6]}"
    if locale != "en":
        unresolved = page.evaluate("""async ({rows,locale,allowed,naturalPairs})=>{
          const m=await import('./tests/reviewed_i18n_lookup.mjs'),bad=[];
          for(const r of rows){
            if(r[0]==='country-option')continue;
            const key=r[0]==='key'||r[0]==='option'?r[1]:r[0]==='attr'?r[2]:r[1];
            if(!allowed.includes(key)&&!(naturalPairs.includes(locale+'|'+key))&&m.t(key,locale)===key)bad.push(key);
            if(r[0]==='key')for(const value of Object.values(r[4]||{}))if(value&&typeof value==='object'&&value.key&&!naturalPairs.includes(locale+'|'+value.key)&&m.t(value.key,locale)===value.key)bad.push(value.key);
          }
          return [...new Set(bad)];
        }""", {"rows": rows, "locale": locale, "allowed": list(NATURAL_IDENTICAL), "naturalPairs": [l+"|"+k for l,k in NATURAL_IDENTICAL_PAIRS]})
        untranslated.extend((where, locale, key) for key in unresolved)


def overflow_details(page):
    return page.evaluate("""()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,offenders:[...document.querySelectorAll('body *')]
      .map(e=>({tag:e.tagName,cls:typeof e.className==='string'?e.className:'',text:(e.innerText||'').trim().slice(0,70),right:Math.round(e.getBoundingClientRect().right),width:Math.round(e.getBoundingClientRect().width),scroll:e.scrollWidth,client:e.clientWidth}))
      .filter(x=>x.right>innerWidth+1&&x.width>0).slice(-8)})""")


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(**launch_options())
    context = browser.new_context(viewport={"width": 1440, "height": 1100}, reduced_motion="reduce", accept_downloads=True)
    page = context.new_page()
    page.set_default_timeout(12000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(BASE, wait_until="domcontentloaded")
    page.wait_for_selector(".landing h1")
    page.evaluate("location.hash='#/signin'")
    page.wait_for_selector("[data-action='open-demo'][data-plan='entrepreneur']")
    reveal_control(page.locator("[data-action='open-demo'][data-plan='entrepreneur']")).click(no_wait_after=True)
    page.wait_for_function("location.hash.startsWith('#/app/')")
    page.wait_for_selector("main#page-content")
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    assert page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.LANGUAGES.map(x=>x.code)}") == LOCALES

    # Actual screen text and accessible names are checked in every supported locale.
    source_by_route = {}
    untranslated = []
    for name, (route, heading) in ROUTES.items():
        page.evaluate("r=>location.hash='#'+r", route)
        page.wait_for_function("expected=>document.querySelector('main#page-content h1')?.textContent.trim()===expected", arg=heading)
        if name == "settings":
            page.evaluate("async()=>(await import('./src/db.js')).checkStorageHealth()")
            page.wait_for_function("async()=>{const m=await import('./src/storage-health.js');const s=m.storageHealth();return s.readable!==null&&s.persistence!=='unchecked'}")
        if name == "legal-terms":
            canonical_legal_body = page.locator(".legal-clause-content").inner_text()
        page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
        rows = snapshot(page, "#page-content")
        assert rows, f"{name}: no rendered application UI captured"
        source_by_route[name] = rows
        for locale in LOCALES:
            reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
            assert page.evaluate("location.hash") == "#" + route, f"{name}/{locale}: route changed"
            check_localized(page, rows, "#page-content", locale, name, untranslated)
            if name == "legal-terms":
                assert page.locator(".legal-clause-content").inner_text() == canonical_legal_body, f"Canonical legal text changed in {locale}"
        reveal_control(page.locator("[data-interface-language]").first).select_option("en")

    if os.environ.get("A3_2_SCOPE_ONLY") == "1":
        assert not untranslated, f"Untranslated application-owned strings: {sorted(set(untranslated))}"
        print(f"A.3.2 screen localization gate passed: {len(ROUTES)} routes x {len(LOCALES)} locales.")
        browser.close()
        raise SystemExit(0)

    # Unsaved Settings values and the German document preview survive the requested language cycle.
    page.evaluate("location.hash='#/app/settings'")
    page.wait_for_selector("#settings-form")
    reveal_control(page.locator('#settings-form [name="name"]')).fill("A3.2 Synthetic Studio")
    reveal_control(page.locator('#settings-form [name="email"]')).fill("a32@example.test")
    reveal_control(page.locator('#settings-form [name="currency"]')).select_option("USD")
    reveal_control(page.locator('#settings-form [name="locale"]')).select_option("de-DE")
    reveal_control(page.locator('#settings-form [name="defaultDocumentLanguage"]')).select_option("de")
    reveal_control(page.locator('#settings-form [name="documentAccent"]')).fill("#a04837")
    reveal_control(page.locator('#settings-form [name="documentLayout"]')).select_option("modern")
    if page.locator('#settings-form [name="workspaceAccent"]').count():
        reveal_control(page.locator('#settings-form [name="workspaceAccent"]')).fill("#244da0")
    preview_before = page.locator('[data-preview-canvas="settings"]').get_attribute("aria-label")
    assert preview_before and "INV-" in preview_before, "Live settings preview did not expose the current A4 document"
    saved_values = page.locator("#settings-form input:not([type=file]),#settings-form select:not([data-settings-interface-language])").evaluate_all("es=>es.map(e=>[e.name,e.value])")
    for locale in ["fi", "et", "de", "uk", "en"]:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        assert page.evaluate("location.hash") == "#/app/settings"
        assert page.locator("#settings-form input:not([type=file]),#settings-form select:not([data-settings-interface-language])").evaluate_all("es=>es.map(e=>[e.name,e.value])") == saved_values, f"Unsaved settings changed in {locale}"
        assert page.locator('[data-preview-canvas="settings"]').get_attribute("aria-label") == preview_before, f"Document preview language/content changed in {locale}"
    reveal_control(page.locator("[data-interface-language]").first).select_option("en")
    reveal_control(page.locator('#settings-form [name="name"]')).fill("")
    invalid_notice=page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Company name is required.','en')}")
    reveal_control(page.locator('#settings-form button[type="submit"]')).click()
    page.wait_for_function("expected=>document.querySelector('.toast span')?.textContent.trim()===expected",arg=invalid_notice)
    assert page.locator('#settings-form [name="name"]').input_value()=="", "Invalid form changed the unsaved company name"
    reveal_control(page.locator('#settings-form [name="name"]')).fill("A3.2 Synthetic Studio")
    save_notice=page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Workspace and document settings saved. Issued documents keep their captured details.','en')}")
    reveal_control(page.locator('#settings-form button[type="submit"]')).click()
    page.wait_for_function("expected=>document.querySelector('.toast span')?.textContent.trim()===expected",arg=save_notice)
    assert "A3.2 Synthetic Studio" in page.locator("#settings-form [name=name]").input_value()

    # Backup file and passphrase controls retain their values when the interface changes.
    page.evaluate("location.hash='#/app/backups'")
    page.wait_for_selector('[data-form="backup-import"]')
    reveal_control(page.locator('#backup-import-password')).fill("Synthetic-only-a32-passphrase")
    reveal_control(page.locator('#backup-file')).set_input_files({"name": "synthetic-test.ipbackup", "mimeType": "application/json", "buffer": b"{}"})
    for locale in ["fi", "et", "de", "uk", "en"]:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        assert page.locator("#backup-import-password").input_value() == "Synthetic-only-a32-passphrase"
        assert page.locator("#backup-file").evaluate("e=>e.files[0]?.name") == "synthetic-test.ipbackup"

    # Exercise the real encrypted backup format and restore UI with synthetic local data.
    backup_contents = page.evaluate('''async()=>{
      const model=await import('./src/model.js'),backup=await import('./src/backup.js');
      const workspace=model.createWorkspace('A3.2 Synthetic Workspace','entrepreneur','fi');
      workspace.org.name='A3.2 Synthetic Studio';workspace.org.email='synthetic@example.test';workspace.org.currency='EUR';
      workspace.settings.documentBranding={...workspace.settings.documentBranding,accent:'#244da0',layout:'compact'};
      workspace.settings.workspaceBranding={accent:'#287858',text:'#ffffff'};
      const client=model.emptyClient();Object.assign(client,{name:'Synthetic Backup Client',email:'client@example.test',country:'Finland'});workspace.clients.push(client);
      workspace.catalog.push({id:'a32-synthetic-service',name:'Synthetic OCR review',description:'Málaga • Αθήνα • Київ',unit:'hours',price:150,taxRate:20});
      const doc=model.makeDocument(workspace,'invoice');doc.documentLanguage='de';doc.clientId=client.id;doc.client={...client};doc.currency='EUR';
      doc.lines=[{...model.emptyLine(),description:'Synthetic consultation',quantity:2,unit:'hours',price:125,taxRate:20}];
      doc.signature={enabled:true,position:'below-notes',size:'large',strokes:[[{x:.1,y:.8},{x:.3,y:.4},{x:.9,y:.6}]]};
      doc.brandingSnapshot={...doc.brandingSnapshot,accent:'#244da0',layout:'compact'};workspace.documents.push(doc);
      return backup.encryptBackup(workspace,'Synthetic-only-a32-passphrase',{interfaceLanguage:'fi'});
    }''')
    reveal_control(page.locator("[data-interface-language]").first).select_option("fi")
    reveal_control(page.locator("#backup-file")).set_input_files({"name": "synthetic-a32.ipbackup", "mimeType": "application/json", "buffer": backup_contents.encode("utf-8")})
    reveal_control(page.locator("#backup-import-password")).fill("Synthetic-only-a32-passphrase")
    restore_notice = page.evaluate("async()=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Backup restored and reread. Existing workspaces were not changed.','fi')}")
    reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click()
    page.wait_for_selector('[data-action="confirm-backup-restore"]')
    if page.locator('#backup-review-ack').count():reveal_control(page.locator('#backup-review-ack')).check()
    reveal_control(page.locator('[data-action="confirm-backup-restore"]')).click()
    page.wait_for_function("location.hash==='#/app/dashboard'")
    page.wait_for_function("expected=>document.querySelector('.toast span')?.textContent.trim()===expected", arg=restore_notice)
    restored = page.evaluate('''async()=>{
      const db=await import('./src/db.js'),model=await import('./src/model.js');
      const all=await db.listWorkspaces(),w=all.find(item=>item.name==='A3.2 Synthetic Workspace');
      if(!w)return null;const d=w.documents[0];return {company:w.org.name,email:w.org.email,client:w.clients[0]?.name,product:w.catalog[0],currency:d.currency,documentLanguage:d.documentLanguage,total:model.calculateDocument(d).total,defaultDocumentLanguage:w.settings.defaultDocumentLanguage,accent:w.settings.documentBranding.accent,layout:d.brandingSnapshot.layout,workspaceAccent:w.settings.workspaceBranding.accent,signature:d.signature.enabled,signatureSize:d.signature.size,signatureStrokes:d.signature.strokes.length,interfaceLanguage:localStorage.getItem('invoicepico_interface_language')};
    }''')
    assert restored == {"company":"A3.2 Synthetic Studio","email":"synthetic@example.test","client":"Synthetic Backup Client","product":{"id":"a32-synthetic-service","name":"Synthetic OCR review","description":"Málaga • Αθήνα • Київ","unit":"hours","price":150,"taxRate":20},"currency":"EUR","documentLanguage":"de","total":300,"defaultDocumentLanguage":"fi","accent":"#244da0","layout":"compact","workspaceAccent":"#287858","signature":True,"signatureSize":"large","signatureStrokes":1,"interfaceLanguage":"fi"}, f"Encrypted restore lost synthetic workspace values: {restored}"

    # A delete confirmation is localized and dismissed; the workspace remains present.
    page.evaluate("location.hash='#/app/settings'")
    wait_for_control(page,'[data-action="delete-workspace"]')
    for locale in LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        expected = page.evaluate("async l=>{const m=await import('./tests/reviewed_i18n_lookup.mjs');return m.t('Delete this workspace and every document in it from this device? This cannot be undone.',l)}", locale)
        messages = []
        page.once("dialog", lambda dialog, messages=messages: (messages.append(dialog.message), dialog.dismiss()))
        reveal_control(page.locator('[data-action="delete-workspace"]')).click()
        assert messages == [expected], f"Delete confirmation not localized in {locale}: expected={expected!r}, got={messages!r}"
    assert page.locator("#settings-form").count() == 1, "Dismissed confirmation deleted the workspace"

    # Responsive sweep of every required screen and width in the six visual locales.
    screenshots = Path(tempfile.gettempdir()) / "invoicepico-a3-2"
    screenshots.mkdir(exist_ok=True)
    overflow = []
    visual_routes = ["settings", "backups", "billing", "help", "legal"]
    for locale in VISUAL_LOCALES:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        for name in visual_routes:
            route, heading = ROUTES[name]
            page.evaluate("r=>location.hash='#'+r", route)
            page.wait_for_function("!!document.querySelector('main#page-content h1')?.textContent.trim()")
            for width in WIDTHS:
                page.set_viewport_size({"width": width, "height": 1100})
                page.wait_for_timeout(120)
                detail = overflow_details(page)
                if detail["scroll"] > width:
                    overflow.append((name, locale, width, detail))
            if name in ["settings", "backups", "billing", "help", "legal"]:
                page.set_viewport_size({"width": 390, "height": 1100})
                page.screenshot(path=str(screenshots / f"{name}-{locale}.png"), full_page=True)
    assert not overflow, f"Horizontal overflow detected: {overflow[:5]}"
    assert not untranslated, f"Untranslated application-owned strings: {sorted(set(untranslated))[:40]}"
    assert not errors, f"Browser runtime errors: {errors}"
    print(f"A.3.2 rendered locale gate passed: {len(ROUTES)} routes x {len(LOCALES)} locales; 240 responsive route/locale/width checks.")
    print(f"A.3.2 screenshots: {screenshots}")
    browser.close()
