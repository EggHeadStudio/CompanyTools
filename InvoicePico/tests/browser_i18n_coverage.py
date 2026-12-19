"""Browser-level InvoicePico localization inventory and responsive gate.
Requires a local server at /InvoicePico/ (default port 8766) and Playwright.
Run: python tests/browser_i18n_coverage.py
Set INVOICEPICO_TEST_URL to override the base URL.
"""
import json, os, re
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
EDGE=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
WIDTHS=[320,375,390,430,768,1024,1440,1920]
REPRESENTATIVE=['en','fi','et','de','es','tr','uk','el']
# Legitimate identical terms include French Active, Estonian Bankgiro + number,
# and Finland in Swedish, Norwegian, Danish and Dutch (Intl region names).
# Recurrence examples retain the user's independent date/currency locale, not UI language.
NATURAL_IDENTICAL_PAIRS={('fr','Active'),('et','Bankgiro number'),
    # D.1.3.2: Status is the native Swedish noun; exact independent regression
    # and per-record linguistic justification remain mandatory.
    ('sv','Status'),
    ('sv','Finland'),('nb','Finland'),('da','Finland'),('nl','Finland'),
    ('fr','Actions'),('fr','Client'),('fr','Documents'),('fr','Signature'),('fr','Entrepreneur'),
    ('ro','Client'),('ro','Document'),('nl','Product'),('nl','Privacy'),('it','Privacy'),
    ('es','Subtotal'),('pt-PT','Subtotal'),('pt-BR','Subtotal'),('ro','Subtotal'),
    ('nl','Website'),('de','Website'),('de','Modern'),('nl','Modern'),('ro','Modern'),
    ('sv','Modern'),('tr','Modern'),('fr','Compact'),('nl','Compact'),('ro','Compact'),
    ('fr','Graphite'),('nl','Percentage (%)'),('da','Version'),('de','Version'),('fr','Version'),('sv','Version'),
}
OUT=Path(os.environ.get('INVOICEPICO_I18N_OUTPUT',str(Path(__file__).resolve().parents[1]/'docs'/'i18n-visual-checks')))
OUT.mkdir(parents=True,exist_ok=True)

def launch_options():
    options={'headless':True,'args':['--no-sandbox']}
    if os.environ.get('INVOICEPICO_BROWSER'): options['executable_path']=os.environ['INVOICEPICO_BROWSER']
    elif EDGE.exists(): options['executable_path']=str(EDGE)
    return options

with sync_playwright() as p:
    browser=p.chromium.launch(**launch_options())
    context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce')
    page=context.new_page(); errors=[]
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.on('dialog',lambda dialog:dialog.accept())
    page.goto(BASE,wait_until='networkidle')
    reveal_control(page.locator('[data-interface-language]').first).select_option('en')
    reveal_control(page.locator('a[href="#/signin"]').first).click()
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click()
    page.wait_for_timeout(250)

    page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),d=await import('./src/db.js');const w=f.c2Fixture();await d.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}")
    page.reload(wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en')

    # Switching between two non-English languages must use the original source,
    # not attempt to reinterpret the first translation as an English key.
    selector=page.locator('[data-interface-language]').first
    expected=page.evaluate("async()=>{const m=await import('./src/i18n.js');return {fi:m.t('Dashboard','fi'),uk:m.t('Dashboard','uk')}}")
    reveal_control(selector).select_option('fi');page.wait_for_timeout(20)
    assert expected['fi'] in '\n'.join(page.locator('.sidebar-nav').all_inner_texts())
    reveal_control(selector).select_option('uk');page.wait_for_timeout(20)
    assert expected['uk'] in '\n'.join(page.locator('.sidebar-nav').all_inner_texts())
    reveal_control(selector).select_option('en');page.wait_for_timeout(20)

    legal_slugs=['terms','privacy','data-backups','billing','consumer-rights','cookies-storage','responsible-computing','company']
    routes=['/','/signin','/withdrawal','/privacy','/legal']+[f'/legal/{slug}' for slug in legal_slugs]+['/app/dashboard','/app/documents','/app/recurring','/app/clients','/app/catalog','/app/scan','/app/backups','/app/settings','/app/more','/app/billing','/app/help','/app/legal']+[f'/app/legal/{slug}' for slug in legal_slugs]
    screens={}
    def go(route):
        page.evaluate('(r)=>location.hash="#"+r',route)
        page.wait_for_timeout(90)
    def go_hash(hash_value):
        page.evaluate('(h)=>location.hash=h',hash_value)
        page.wait_for_timeout(90)
    def visible_text():
        return page.evaluate('''() => {const path=el=>{const parts=[];while(el&&el!==document.body){const tag=el.tagName.toLowerCase(),siblings=[...el.parentElement.children].filter(x=>x.tagName===el.tagName);parts.unshift(`${tag}:nth-of-type(${siblings.indexOf(el)+1})`);el=el.parentElement}return parts.join('>')};const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);const a=[];while(w.nextNode()){const n=w.currentNode,el=n.parentElement;if(!el||el.closest('[data-no-i18n],[data-document-content],.legal-document-content,input,textarea,select,[contenteditable="true"]'))continue;const text=n.nodeValue.trim();if(text&&el.getClientRects().length){const index=[...n.parentNode.childNodes].filter(x=>x.nodeType===Node.TEXT_NODE).indexOf(n);a.push({path:path(el)+`::text(${index})`,text})}}return a}''')
    def visible_attributes():
        return page.evaluate('''() => {const path=el=>{const parts=[];while(el&&el!==document.body){const tag=el.tagName.toLowerCase(),siblings=[...el.parentElement.children].filter(x=>x.tagName===el.tagName);parts.unshift(`${tag}:nth-of-type(${siblings.indexOf(el)+1})`);el=el.parentElement}return parts.join('>')};return [...document.querySelectorAll('body *')].flatMap(el=>{if(el.closest('[data-no-i18n],[data-document-content],.legal-document-content')||el.matches('canvas[data-preview-canvas]')||!el.getClientRects().length)return [];return ['aria-label','title','placeholder'].map(attr=>({path:path(el),attr,value:el.getAttribute(attr)})).filter(x=>x.value)})}''')
    def add(route):
        screens[route]={'hash':page.evaluate('location.hash'),'text':[node['text'] for node in visible_text()]}

    for route in routes:
        go(route);add(route)

    # Include the recurring-template editor in the live route/locale/width matrix.
    go('/app/recurring');reveal_control(page.locator('[data-action="new-recurring-template"]').first).click()
    page.wait_for_selector('[data-form="recurring-template"]');add('/app/recurring#new-template-modal')
    reveal_control(page.locator('[data-action="close-modal"]').first).click();page.wait_for_timeout(40)

    for kind in ['invoice','quote','receipt','credit','payslip']:
        go('/app/documents')
        button=page.locator(f'[data-action="new-doc"][data-kind="{kind}"]').first
        try: reveal_control(button).wait_for(state='visible',timeout=3000)
        except Exception: pass
        assert button.count(),f'{kind} creation control is missing from Documents'
        reveal_control(button).click();page.wait_for_function("location.hash.startsWith('#/app/doc/')",timeout=5000);page.wait_for_timeout(180)
        assert page.locator('.editor-form').count(),f'{kind} editor did not open: {page.evaluate("location.hash")}'
        assert 'Not found' not in page.locator('#app').inner_text(),f'{kind} editor opened a missing document'
        route='/app/doc/'+kind;add(route)
        go('/app/documents')

    go('/app/clients')
    if page.locator('[data-action="open-client"]').count():
        reveal_control(page.locator('[data-action="open-client"]').first).click();page.wait_for_timeout(80);add('/app/clients#new-client-modal')
        reveal_control(page.locator('[data-action="dismiss-modal"]')).click(position={'x':5,'y':5})
    go('/app/catalog')
    if page.locator('[data-action="open-item"]').count():
        reveal_control(page.locator('[data-action="open-item"]').first).click();page.wait_for_timeout(80);add('/app/catalog#new-item-modal')
        reveal_control(page.locator('[data-action="dismiss-modal"]')).click(position={'x':5,'y':5})
    go('/app/scan')
    if page.locator('#scan-text').count():
        reveal_control(page.locator('#scan-text')).fill('Acme Ltd\nBusiness Avenue 10\ncontact@acme.com\nVAT ID: GB123456789')
        reveal_control(page.locator('[data-action="parse-scan"]')).click();page.wait_for_timeout(60);add('/app/scan#review')

    # A language change keeps a currently open modal and its unsaved field value.
    go('/app/clients');reveal_control(page.locator('[data-action="open-client"]')).click();page.wait_for_timeout(80)
    modal_name=page.locator('[data-form="client"] input[name="name"]');reveal_control(modal_name).fill('Unsaved modal localization draft')
    modal_hash=page.evaluate('location.hash');selector=page.locator('[data-interface-language]').first
    for language in ['fi','uk','en']:
        reveal_control(selector).select_option(language);page.wait_for_timeout(30)
        assert modal_name.input_value()=='Unsaved modal localization draft'
        assert page.locator('[data-form="client"]').is_visible()
        assert page.evaluate('location.hash')==modal_hash
    reveal_control(page.locator('[data-action="dismiss-modal"]')).click(position={'x':5,'y':5})

    # Confirm that an interface-language change does not rerender or discard an active draft.
    go('/app/documents')
    button=page.locator('[data-action="new-doc"][data-kind="invoice"]').first
    if button.count():
        reveal_control(button).click();page.wait_for_timeout(100)
        picker=page.locator('[data-client-picker]')
        if picker.count() and picker.locator('option').count()>1:
            reveal_control(picker).select_option(index=1);page.wait_for_timeout(150)
        reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Unsaved localization draft')
        reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('123.45')
        reveal_control(page.locator('[data-line="0"][data-lfield="taxRate"]')).fill('25')
        page.wait_for_timeout(500)
        selector=page.locator('[data-interface-language]').first
        number_before=page.locator('[data-doc-field="number"]').input_value()
        document_language_before=page.locator('#document-language').input_value()
        client_before=page.locator('[data-client-picker]').input_value()
        route_before=page.evaluate('location.hash')
        financial_before=page.evaluate('''async()=>{const {readWorkspace}=await import('./src/db.js');const {calculateDocument}=await import('./src/model.js');const ws=await readWorkspace(localStorage.getItem('invoicepico_active'));const d=ws.documents.find(x=>x.id===location.hash.split('/').pop());return {totals:calculateDocument(d),currency:d.currency,documentLanguage:d.documentLanguage,taxRate:d.lines[0].taxRate,price:d.lines[0].price,quantity:d.lines[0].quantity}}''')
        for language in ['fi','uk','en']:
            reveal_control(selector).select_option(language);page.wait_for_timeout(30)
            assert page.locator('[data-line="0"][data-lfield="description"]').input_value()=='Unsaved localization draft'
            assert page.locator('[data-doc-field="number"]').input_value()==number_before
            assert page.locator('#document-language').input_value()==document_language_before
            assert page.locator('[data-client-picker]').input_value()==client_before
            assert page.evaluate('location.hash')==route_before
            financial_after=page.evaluate('''async()=>{const {readWorkspace}=await import('./src/db.js');const {calculateDocument}=await import('./src/model.js');const ws=await readWorkspace(localStorage.getItem('invoicepico_active'));const d=ws.documents.find(x=>x.id===location.hash.split('/').pop());return {totals:calculateDocument(d),currency:d.currency,documentLanguage:d.documentLanguage,taxRate:d.lines[0].taxRate,price:d.lines[0].price,quantity:d.lines[0].quantity}}''')
            assert financial_after==financial_before

    # Current C-phase states: real authenticated file review and existing financial histories.
    review_text=page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),b=await import('./src/backup.js');return b.encryptBackup(f.c2Fixture(),f.C2_PASSWORD)}")
    def open_backup_review(legacy=False):
        go('/app/backups')
        page.evaluate("()=>{window.__reviewEvents=[];if(window.__reviewWatcher)return;window.__reviewWatcher=true;for(const kind of ['change','input','submit'])document.addEventListener(kind,e=>{if(e.target.id?.startsWith('backup')||e.target.dataset?.form==='backup-import')window.__reviewEvents.push({kind,id:e.target.id,form:e.target.dataset?.form,length:e.target.value?.length})},true)}")
        if legacy:
            reveal_control(page.locator('#backup-file')).set_input_files(str(Path(__file__).parent/'fixtures/c2-legacy-v1.ipbackup'));password='legacy-test-passphrase-only'
        else:
            reveal_control(page.locator('#backup-file')).set_input_files({'name':'global-synthetic.ipbackup','mimeType':'application/json','buffer':review_text.encode()});password='C2 synthetic only - strong test passphrase'
        reveal_control(page.locator('#backup-import-password')).fill(password);assert page.locator('[data-action="confirm-backup-restore"]').count()==0;reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click()
        try:page.wait_for_selector('[data-action="confirm-backup-restore"]')
        except Exception:
            print({'reviewLegacy':legacy,'status':page.locator('[data-backup-status]').inner_text(),'pageErrors':errors,'events':page.evaluate('window.__reviewEvents'),'passwordLength':page.locator('#backup-import-password').input_value().__len__()},flush=True);raise
    open_backup_review();add('/app/backups#verified-review')
    open_backup_review(True);add('/app/backups#legacy-review')
    go('/app/doc/invoice-issued');page.wait_for_selector('.invoice-payment-card');add('/app/doc/invoice#payment-summary')
    go('/app/doc/credit');page.wait_for_selector('.credit-note-card');add('/app/doc/credit#credit-summary')
    # D.1.1: actual financial dialogs were absent from the previous global matrix.
    financial_dialogs={
        '/app/doc/invoice#payment-modal':('open-payment','invoice-payment'),
        '/app/doc/invoice#payment-validation':('open-payment','invoice-payment'),
        '/app/doc/invoice#credit-note-modal':('create-credit-note','create-credit-note'),
        '/app/doc/invoice#reminder-modal':('create-payment-reminder','payment-reminder'),
        '/app/doc/invoice#payment-reversal-modal':('reverse-payment','payment-reversal'),
    }
    for name,(action,form) in financial_dialogs.items():
        go('/app/doc/invoice-issued');reveal_control(page.locator(f'[data-action="{action}"]').first).click()
        page.wait_for_selector(f'[data-form="{form}"]')
        if name.endswith('#payment-validation'):
            reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('0');reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click();page.wait_for_selector('.toast')
        add(name)
        reveal_control(page.locator('[data-action="close-modal"]')).click()
    go('/app/settings');page.evaluate("async()=>(await import('./src/storage-health.js')).storageFailure(new DOMException('Synthetic quota failure','QuotaExceededError'))");add('/app/settings#storage-failure')

    # Dictionary keys are loaded from the same shipped module used by the app.
    catalog=page.evaluate('''async()=>{const m=await import('./src/i18n.js'),q=await import('./tests/i18n_catalog_quality.mjs');const locales=m.LANGUAGES.map(x=>x.code),keys=m.TRANSLATION_SOURCE_KEYS,vars=s=>[...String(s).matchAll(/\\{(\\w+)\\}/g)].map(x=>x[1]).sort().join(',');return {locales,keys,encodingFindings:Object.fromEntries(locales.map(locale=>[locale,keys.filter(key=>q.catalogEncodingProblem(key,m.t(key,locale),locale))])),keyCounts:Object.fromEntries(locales.map(locale=>[locale,keys.filter(key=>m.hasTranslation(key,locale)).length])),missing:Object.fromEntries(locales.map(locale=>[locale,keys.filter(key=>!m.hasTranslation(key,locale))])),empty:m.EMPTY_TRANSLATION_KEYS,placeholderMismatches:Object.fromEntries(locales.map(locale=>[locale,keys.filter(key=>vars(m.t(key,'en'))!==vars(m.t(key,locale)))])),pluralCategories:Object.fromEntries(locales.map(locale=>{const rule=new Intl.PluralRules(m.documentLocale(locale));return [locale,rule.resolvedOptions().pluralCategories]})),unchangedEnglishCatalogKeys:Object.fromEntries(locales.filter(locale=>locale!=='en').map(locale=>[locale,keys.filter(key=>m.t(key,'en')===m.t(key,locale))]))}}''')
    source_keys=catalog['keys']
    # D.1.2: audit the real disclosed fields and both editor-owned forms as well
    # as the compact default screens. Open summaries with normal browser clicks.
    def expand_sections():
        for section in page.locator('details[data-ux-section]').all():
            if not section.evaluate('e=>e.open'):
                reveal_control(section.locator(':scope > summary')).click()
    def expand_document_actions():
        for menu in page.locator('details.document-actions-menu').all():
            if not menu.evaluate('e=>e.open'):reveal_control(menu.locator(':scope > summary')).click()
    def compact_sections(company=False):
        # A previous expanded-state visit must not turn a compact-state audit
        # into another expanded audit through the user's retained UI preference.
        for section in reversed(page.locator('details[data-ux-section]').all()):
            wanted=company and section.get_attribute('data-ux-section')=='company'
            if section.evaluate('e=>e.open')!=wanted:
                reveal_control(section.locator(':scope > summary')).click()
    go('/app/settings');expand_sections();add('/app/settings#expanded-sections')
    # One additional meaningful state: unsaved Swedish agreement setup, including
    # the separate reference explainer. Every original state/assertion remains.
    go('/app/settings');expand_sections()
    reveal_control(page.locator('[name="paymentProfileCountry"]')).select_option('SE')
    reveal_control(page.locator('[name="swedishOcrMode"]')).select_option('ocr4')
    reveal_control(page.locator('[name="swedishOcrLengths"]')).fill('12, 14')
    add('/app/settings#payment-setup')
    invoice_hash=screens['/app/doc/invoice']['hash']
    go_hash(invoice_hash);expand_sections();add('/app/doc/invoice#expanded-sections')
    go_hash(invoice_hash);reveal_control(page.locator('[data-action="editor-new-client"]')).click();page.wait_for_selector('[data-form="client"]');add('/app/doc/invoice#new-client-modal');reveal_control(page.locator('[data-action="close-modal"]')).click()
    reveal_control(page.locator('[data-action="editor-company"]')).click();page.wait_for_selector('[data-form="company-profile"]');add('/app/doc/invoice#company-profile-modal');reveal_control(page.locator('[data-action="close-modal"]')).click()
    # Application-owned source-link captions must not be hidden as user data.
    for kind in ['credit','converted']:
        go('/app/doc/'+kind);page.wait_for_selector('.editor-form');expand_document_actions();add('/app/doc/'+kind+'#document-actions')
    # Optional orchestration discovery only. Acceptance still runs every discovered
    # state through this same unchanged locale/width/detection loop in disjoint groups.
    if os.environ.get('INVOICEPICO_I18N_ROUTE_LIST'):
        Path(os.environ['INVOICEPICO_I18N_ROUTE_LIST']).write_text(json.dumps(list(screens)),encoding='utf-8')
        context.close();browser.close();raise SystemExit(0)
    untranslated={}; untranslated_attributes={}; untranslated_options={}; option_checks=0; layout_collisions=[]; overflow=[]; screenshot_paths=[]
    storage_failure_restorations=0
    active_validation_checks=0
    def restore_state(route):
        global storage_failure_restorations
        if page.locator('#modal-root .modal').count():
            reveal_control(page.locator('[data-action="close-modal"]').first).click()
        if route in ('/app/backups#verified-review','/app/backups#legacy-review'):
            open_backup_review(route.endswith('legacy-review'));return
        go_hash(screens[route]['hash'])
        if route.endswith('#expanded-sections'):expand_sections()
        elif route.endswith('#payment-setup'):
            expand_sections()
            reveal_control(page.locator('[name="paymentProfileCountry"]')).select_option('SE')
            reveal_control(page.locator('[name="swedishOcrMode"]')).select_option('ocr4')
            reveal_control(page.locator('[name="swedishOcrLengths"]')).fill('12, 14')
        elif route.startswith('/app/settings'):compact_sections(company=True)
        elif route.startswith('/app/doc/'):compact_sections()
        if route.endswith('#document-actions'):expand_document_actions()
        if route.endswith('#new-client-modal') and route.startswith('/app/doc/'):
            reveal_control(page.locator('[data-action="editor-new-client"]')).click();page.wait_for_selector('[data-form="client"]')
        if route.endswith('#company-profile-modal'):
            reveal_control(page.locator('[data-action="editor-company"]')).click();page.wait_for_selector('[data-form="company-profile"]')
        if route=='/app/settings#storage-failure':
            # Navigation can clear the synthetic health failure. Recreate it for
            # every measured width, rather than auditing ordinary Settings twice.
            options_before=page.locator('select option').all_text_contents()
            page.evaluate("async()=>(await import('./src/storage-health.js')).storageFailure(new DOMException('Synthetic quota failure','QuotaExceededError'))")
            page.wait_for_selector('[data-storage-failure] [data-action="reload-stored-workspace"]')
            assert page.locator('select option').all_text_contents()==options_before
            storage_failure_restorations+=1
        if route in financial_dialogs:
            action,form=financial_dialogs[route]
            reveal_control(page.locator(f'[data-action="{action}"]').first).click();page.wait_for_selector(f'[data-form="{form}"]')
            if route.endswith('#payment-validation'):
                reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('0');reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click();page.wait_for_selector('.toast')
        if route.startswith('/app/doc/') and not page.locator('.editor-form').count():
            kind=route.split('/')[-1]
            go('/app/documents')
            button=page.locator(f'[data-action="new-doc"][data-kind="{kind}"]').first
            reveal_control(button).wait_for(state='visible',timeout=3000);reveal_control(button).click()
            page.wait_for_function("location.hash.startsWith('#/app/doc/')",timeout=5000);page.wait_for_selector('.editor-form')
            screens[route]['hash']=page.evaluate('location.hash')
        if route.endswith('#new-client-modal') and not page.locator('[data-form="client"]').is_visible():
            reveal_control(page.locator('[data-action="open-client"]').first).click();page.wait_for_selector('[data-form="client"]')
        elif route.endswith('#new-item-modal') and not page.locator('[data-form="item"]').is_visible():
            reveal_control(page.locator('[data-action="open-item"]').first).click();page.wait_for_timeout(80)
        elif route.endswith('#new-template-modal') and not page.locator('[data-form="recurring-template"]').is_visible():
            reveal_control(page.locator('[data-action="new-recurring-template"]').first).click();page.wait_for_selector('[data-form="recurring-template"]')
        elif route.endswith('#review') and page.locator('#scan-text').count() and not page.locator('[data-form="scanned-contact"]').count():
            reveal_control(page.locator('#scan-text')).fill('Acme Ltd\nBusiness Avenue 10\ncontact@acme.com\nVAT ID: GB123456789')
            reveal_control(page.locator('[data-action="parse-scan"]')).click();page.wait_for_timeout(60)
    if os.environ.get('INVOICEPICO_I18N_ONLY_ROUTES'):
        selected=set(os.environ['INVOICEPICO_I18N_ONLY_ROUTES'].split(','));screens={r:v for r,v in screens.items() if r in selected};assert selected==set(screens)
    for route in screens:
        print('AUDIT',route,flush=True)
        for width in WIDTHS:
            restore_state(route)
            selector=page.locator('[data-interface-language]').first
            page.set_viewport_size({'width':width,'height':900})
            page.wait_for_timeout(30)
            if selector.count(): reveal_control(selector).select_option('en')
            else: page.evaluate("async()=>{const m=await import('./src/i18n.js');m.translateDom(document.body,'en')}")
            english_nodes=visible_text(); english_attrs=visible_attributes()
            for locale in catalog['locales']:
                # Recreate the transient error before every locale. The toast's
                # ordinary expiry must not turn a validation-state visit into
                # an unvalidated payment form under slow/shared machine load.
                if route.endswith('#payment-validation'):
                    reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('0');reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click();page.wait_for_selector('.toast')
                if selector.count(): reveal_control(selector).select_option(locale)
                else: page.evaluate("async (code)=>{const m=await import('./src/i18n.js');m.translateDom(document.body,code)}",locale)
                if route.endswith('#payment-validation'):
                    expected_error=page.evaluate("async locale=>(await import('./src/i18n.js')).t('Payment amount must be greater than zero.',locale)",locale)
                    assert page.locator('.toast').inner_text().strip()==expected_error,(locale,width,'active validation message')
                    active_validation_checks+=1
                translated_nodes=visible_text(); translated_attrs=visible_attributes()
                # Native select options have no visible text-node rectangles. Check their
                # explicit source keys separately, including disabled visible selectors.
                options=page.evaluate('''async locale=>{const i=await import('./src/i18n.js');const region=new Intl.DisplayNames([i.documentLocale(locale)],{type:'region'});return [...document.querySelectorAll('option[data-i18n-option],option[data-country-code]')].filter(o=>o.closest('select')?.getClientRects().length&&!o.closest('[data-no-i18n],[data-document-content]')).map(o=>{const key=o.dataset.i18nOption;const expected=o.dataset.countryCode?region.of(o.dataset.countryCode):(o.dataset.i18nOptionPrefix||'')+i.t(key,locale)+(o.dataset.i18nOptionSuffix||'');return {key:key||o.dataset.countryCode,actual:o.textContent,expected,missing:key&&!i.hasTranslation(key,locale)}})}''',locale)
                option_checks+=len(options)
                failures=[x for x in options if x['missing'] or x['actual']!=x['expected']]
                if failures:untranslated_options.setdefault(route,{}).setdefault(locale,[]).extend(x for x in failures if x not in untranslated_options[route][locale])
                translated_by_path={node['path']:node['text'] for node in translated_nodes}
                unchanged=[]
                for node in english_nodes:
                    source=node['text']
                    if translated_by_path.get(node['path'])==source and re.search(r'[A-Za-z\u00c0-\u024f\u0370-\u052f]',source) and not re.fullmatch(r'(InvoicePico|EggHeadStudio|Company Tools|EUR|USD|GBP|VAT|IBAN|BIC|SWIFT|BIC / SWIFT|PDF|OCR|FAQ|HTTP|A4|Letter|LU)',source,re.I) and (locale,source) not in NATURAL_IDENTICAL_PAIRS:
                        unchanged.append(source)
                if locale!='en' and unchanged:
                    untranslated.setdefault(route,{}).setdefault(locale,set()).update(unchanged)
                english_attr_map={(x['path'],x['attr']):x['value'] for x in english_attrs}
                translated_attr_map={(x['path'],x['attr']):x['value'] for x in translated_attrs}
                unchanged_attr=[source for key,source in english_attr_map.items() if key in translated_attr_map and source==translated_attr_map[key] and re.search(r'[A-Za-z\u00c0-\u024f\u0370-\u052f]',source) and not re.fullmatch(r'(InvoicePico|EggHeadStudio|Company Tools|EUR|USD|GBP|VAT|IBAN|BIC|SWIFT|BIC / SWIFT|PDF|OCR|FAQ|HTTP|A4|Letter|LU)',source,re.I) and (locale,source) not in NATURAL_IDENTICAL_PAIRS]
                if locale!='en' and unchanged_attr:
                    untranslated_attributes.setdefault(route,{}).setdefault(locale,set()).update(unchanged_attr)
                collisions=page.evaluate("async()=>(await import('./tests/i18n_catalog_quality.mjs')).headerLayoutProblems()")
                if collisions:layout_collisions.append({'route':route,'locale':locale,'width':width,'problems':collisions})
                if page.evaluate('document.documentElement.scrollWidth>window.innerWidth'):
                    overflow.append({'route':route,'locale':locale,'width':width,'scrollWidth':page.evaluate('document.documentElement.scrollWidth')})
                if route in ('/app/doc/invoice','/app/documents','/app/settings','/app/backups#verified-review','/app/backups#legacy-review','/app/recurring#new-template-modal','/app/doc/invoice#payment-summary','/app/doc/credit#credit-summary') and width in (390,1440) and locale in ('en','fi'):
                    if route=='/app/settings':reveal_control(page.locator('#data-storage')).scroll_into_view_if_needed()
                    if route.endswith('payment-summary'):reveal_control(page.locator('.invoice-payment-card')).scroll_into_view_if_needed()
                    if route.endswith('credit-summary'):reveal_control(page.locator('.credit-note-card')).scroll_into_view_if_needed()
                    target=OUT/(re.sub(r'[^a-z0-9]+','-',route.lower()).strip('-')+f'-{locale}-{width}.png');page.screenshot(path=str(target));screenshot_paths.append(str(target))
                    if route=='/app/backups#verified-review':
                        reveal_control(page.locator('[data-action="confirm-backup-restore"]')).scroll_into_view_if_needed()
                        target=OUT/f'restore-confirmation-{locale}-{width}.png';page.screenshot(path=str(target));screenshot_paths.append(str(target))
                if route=='/app/dashboard' and width==390 and locale in REPRESENTATIVE:
                    page.set_viewport_size({'width':390,'height':844})
                    target=OUT/f'dashboard-{locale}-390.png'
                    page.screenshot(path=str(target),full_page=True)
                    screenshot_paths.append(str(target.relative_to(OUT.parent)).replace('\\','/'))

        (OUT/'partial.json').write_text(json.dumps({'untranslated':{r:{l:sorted(v) for l,v in ls.items()} for r,ls in untranslated.items()},'attributes':{r:{l:sorted(v) for l,v in ls.items()} for r,ls in untranslated_attributes.items()},'options':untranslated_options,'layoutCollisions':layout_collisions,'overflow':overflow,'errors':errors},ensure_ascii=False),encoding='utf-8')
    untranslated={route:{locale:sorted(values) for locale,values in languages.items()} for route,languages in untranslated.items()}
    untranslated_attributes={route:{locale:sorted(values) for locale,values in languages.items()} for route,languages in untranslated_attributes.items()}
    result={'baseUrl':BASE,'widths':WIDTHS,'responsiveMatrixCombinations':len(screens)*len(WIDTHS)*len(catalog['locales']),'localeCount':len(catalog['locales']),'sourceKeyCount':len(source_keys),'catalogKeysPerLocale':catalog['keyCounts'],'missingCatalogKeys':catalog['missing'],'emptyTranslationKeys':catalog['empty'],'pluralCategories':catalog['pluralCategories'],'placeholderMismatches':catalog['placeholderMismatches'],'unchangedEnglishCatalogKeys':catalog['unchangedEnglishCatalogKeys'],'screens':{route:{'hash':screen['hash'],'visibleTextNodes':len(screen['text']),'uniqueTextNodes':len(set(screen['text']))} for route,screen in screens.items()},'untranslatedCandidatesByScreenAndLocale':untranslated,'untranslatedAttributesByScreenAndLocale':untranslated_attributes,'overflow':overflow,'representativeScreenshots':screenshot_paths,'unsavedDraftAndFinancialDataPreserved':True,'pageErrors':errors}
    report=OUT/'I18N_SOURCE_AUDIT.json' if os.environ.get('INVOICEPICO_I18N_OUTPUT') else OUT.parent/'I18N_SOURCE_AUDIT.json'
    result['layoutCollisions']=layout_collisions
    result['corruptCatalogValues']=catalog['encodingFindings']
    result['activeValidationLocaleWidthChecks']=active_validation_checks
    result['optionTranslationChecks']=option_checks
    result['untranslatedOptionsByScreenAndLocale']=untranslated_options
    result['activeStorageFailureRestorations']=storage_failure_restorations
    report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps({'locales':result['localeCount'],'sourceKeys':result['sourceKeyCount'],'catalogKeysPerLocale':catalog['keyCounts'],'screens':result['screens'],'untranslatedScreenCount':len(untranslated),'overflowCount':len(overflow),'screenshots':screenshot_paths,'unsavedDraftAndFinancialDataPreserved':True,'pageErrors':errors,'report':str(report)},ensure_ascii=False,indent=2))
    # This gate intentionally fails while any catalog key, rendered string, responsive
    # width or browser error remains unresolved. Use the resulting JSON for exact findings.
    if any(catalog['encodingFindings'].values()) or any(catalog['missing'].values()) or any(catalog['empty'].values()) or any(catalog['placeholderMismatches'].values()) or untranslated or untranslated_attributes or untranslated_options or layout_collisions or overflow or errors:
        raise SystemExit(1)
    context.close();browser.close()
