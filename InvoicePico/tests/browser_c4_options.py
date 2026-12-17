"""Select labels are application text even when native options lack DOM rectangles."""
import json,os
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c4';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
CHECK="""async locale=>{const i=await import('./src/i18n.js'),region=new Intl.DisplayNames([i.documentLocale(locale)],{type:'region'});return [...document.querySelectorAll('option[data-i18n-option],option[data-country-code]')].filter(o=>o.closest('select')?.getClientRects().length).map(o=>{const key=o.dataset.i18nOption,expected=o.dataset.countryCode?region.of(o.dataset.countryCode):(o.dataset.i18nOptionPrefix||'')+i.t(key,locale)+(o.dataset.i18nOptionSuffix||'');return {key:key||o.dataset.countryCode,actual:o.textContent,expected,missing:key&&!i.hasTranslation(key,locale)}})}"""
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True);page=browser.new_page(viewport={'width':390,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda dialog:dialog.accept());page.goto(BASE);page.wait_for_selector('[data-interface-language]')
    page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),d=await import('./src/db.js'),m=await import('./src/model.js');const w=f.c2Fixture();for(const kind of ['receipt','payslip','invoice']){const doc=m.makeDocument(w,kind);doc.id='c4-options-'+kind;if(kind==='invoice'){doc.paymentReference={scheme:'iso11649',value:'RF18539007547034'};doc.sepaRemittanceMode='rf'}w.documents.push(doc)}w.paymentReminders[0].status='prepared';delete w.paymentReminders[0].manualSend;await d.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/dashboard'}");page.reload();page.wait_for_selector('main#page-content');locales=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(x=>x.code)");checks=0;states=[]
    def check(name):
        global checks
        values=page.locator('select:not([data-interface-language])').evaluate_all('ss=>ss.map(s=>s.value)')
        for locale in locales:
            page.locator('[data-interface-language]').select_option(locale);options=page.evaluate(CHECK,locale)
            assert all(not x['missing'] and x['actual']==x['expected'] for x in options),(name,locale,[x for x in options if x['missing'] or x['actual']!=x['expected']])
            assert page.locator('select:not([data-interface-language])').evaluate_all('ss=>ss.map(s=>s.value)')==values
            checks+=len(options)
        states.append(name)
    for route in ['documents','settings','doc/invoice-issued','doc/credit','doc/quote','doc/c4-options-receipt','doc/c4-options-payslip','doc/c4-options-invoice','scan']:
        page.evaluate('(r)=>location.hash="#/app/"+r',route);page.wait_for_timeout(120);check(route)
    page.locator('#scan-text').fill('C4 synthetic OCR option test\nsynthetic@example.test');page.locator('[data-action="parse-scan"]').click();page.wait_for_selector('[data-form="scanned-contact"]');check('scan-review')
    page.evaluate("location.hash='#/app/recurring'");page.locator('[data-action="new-recurring-template"]').first.click();page.wait_for_selector('[data-form="recurring-template"]');page.locator('[name="frequency"]').select_option('quarterly');page.locator('[name="templateName"]').fill('C4 unsaved option draft');check('recurring-template')
    assert page.locator('[name="templateName"]').input_value()=='C4 unsaved option draft'
    page.locator('[data-interface-language]').select_option('fi');page.screenshot(path=str(OUT/'options-recurring-fi-390.png'));page.locator('[data-action="close-modal"]').first.click()
    page.evaluate("location.hash='#/app/doc/invoice-issued'");page.locator('[data-action="mark-reminder-sent"]').click();page.wait_for_selector('.modal');check('manual-reminder-send');page.locator('[data-action="close-modal"]').first.click()
    page.evaluate("location.hash='#/app/doc/credit'");page.wait_for_selector('.credit-note-card');responsive=0
    for width in [320,375,390,430,768,1024,1440,1920]:
        page.set_viewport_size({'width':width,'height':900})
        for locale in locales:
            page.locator('[data-interface-language]').select_option(locale);assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),(width,locale)
            assert page.evaluate("()=>[...document.querySelectorAll('.credit-note-summary-grid>div')].every(e=>{const a=e.querySelector('span').getBoundingClientRect(),b=e.querySelector('strong').getBoundingClientRect();return Math.min(a.right,b.right)<=Math.max(a.left,b.left)+1||Math.min(a.bottom,b.bottom)<=Math.max(a.top,b.top)+1})"),(width,locale,'overlapping credit labels/amounts')
            assert page.evaluate("async()=>!(await import('./tests/i18n_catalog_quality.mjs')).headerLayoutProblems().length"),(width,locale,'overlapping header controls')
            responsive+=1
            if (width,locale) in [(390,'fi'),(320,'nl'),(1440,'en')]:
                page.locator('.credit-note-card').scroll_into_view_if_needed();page.screenshot(path=str(OUT/f'credit-fixed-{locale}-{width}.png'))
    assert not errors,errors
    browser.close();(OUT/'select-options.json').write_text(json.dumps({'states':states,'locales':len(locales),'optionChecks':checks,'creditResponsiveCases':responsive,'headerResponsiveCases':responsive,'selectedValuesPreserved':True,'unsavedTemplatePreserved':True,'pageErrors':errors,'result':'PASS'},indent=2),encoding='utf-8');print('PASS C.4 select labels',checks,'checks',len(states),'states;',responsive,'credit layout cases')
