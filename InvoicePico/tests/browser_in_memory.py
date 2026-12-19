"""Browser test under restricted Chromium navigation: injects app into about:blank with a fake IndexedDB.
This verifies UI and calculation but NOT actual IndexedDB persistence or GitHub Pages routing.
"""
from pathlib import Path
import base64, re
import os, shutil, tempfile
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
PROJECT=Path(__file__).resolve().parents[1]
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
OUT=Path(tempfile.gettempdir())
CHROMIUM=os.environ.get('PLAYWRIGHT_CHROMIUM') or shutil.which('chromium') or r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe'
JS=['@core/config','@core/i18n','@core/storage','@core/operations','@core/backup','@core/ui','display-branding','i18n-display-branding','tier-presentation','payment-settings-ui','i18n-d1-4-1','app-config','release-readiness','i18n-c4','i18n-c2','backup-validation','backup-crypto','backup-file','backup-jobs','backup-ui','storage-health','i18n-c1','i18n-extra','i18n-generated','i18n-a1-public','i18n-a2-editor','i18n-a3-1','i18n-a3-2','i18n-b1','i18n-b2-1','i18n-b2-2','i18n-b3-1','i18n-b3-2','i18n-b3-3-2','i18n-b4-1','i18n-b4-2','i18n-b4-3-1','i18n-b4-3-2','i18n-b4-4-1','payment-reminders','qrcodegen-nayuki','payment-reference','payment-code-fi','payment-code-epc','recurring-invoices','i18n-payment-ux','i18n-d1-2','i18n-d1-3-1','i18n-d1-3-2','i18n','model','invoice-payment-ui','workspace-ux','db','backup','pdf','ocr','stripe','icons','legal','app']
parts=[]
for name in JS:
    source=((PROJECT.parent/'CompanyToolsCore/src/v1'/f'{name[6:]}.js') if name.startswith('@core/') else (PROJECT/'src'/f'{name}.js')).read_text(encoding='utf-8')
    exported=re.findall(r'export\s+(?:async\s+)?(?:function|const|let)\s+(\w+)',source)
    source=re.sub(r'^import .*?;\s*$', '', source, flags=re.MULTILINE)
    source=re.sub(r'\bexport\s+(?=(?:const|let|var|function|class|async))','',source)
    source=re.sub(r'^export\s+\{[^}]*\}(?:\s+from\s+[^;]+)?;\s*$', '', source, flags=re.MULTILINE)
    if name=='qrcodegen-nayuki': source=source.replace('export default qrcodegen;','globalThis.qrcodegen=qrcodegen;')
    if name=='i18n-b3-1':
        for private_name in ('locales','rows','validStatus','previewHelp'):
            source=re.sub(rf'\b{private_name}\b',f'b3_1_{private_name}',source)
    if name=='i18n-b4-1': source=re.sub(r'\bLOCALES\b','b4_1_LOCALES',source)
    if name=='payment-code-fi': source=re.sub(r'\bfail\b','fiFail',source)
    if name=='payment-code-epc':
        source=re.sub(r'\bfail\b','epcFail',source)
        source=re.sub(r'\bmod97\b','epcMod97',source)
        source=re.sub(r'\bencoder\b','epcEncoder',source)
    if name=='icons':
        svg=(PROJECT/'assets'/'logo.svg').read_bytes()
        image='data:image/svg+xml;base64,'+base64.b64encode(svg).decode()
        source=source.replace('./assets/logo.svg',image)
    if name.startswith('@core/') or name in ['display-branding','i18n-display-branding','tier-presentation','payment-settings-ui','i18n-d1-4-1','workspace-ux','i18n-d1-2','i18n-d1-3-1','i18n-d1-3-2','i18n-payment-ux','display-branding','i18n-display-branding','tier-presentation','payment-settings-ui','i18n-d1-4-1','app-config','release-readiness','stripe','backup','i18n-c4','i18n-c2','backup-validation','backup-crypto','backup-file','backup-jobs','backup-ui']:
        source=source.replace('import.meta.url',repr(BASE+'src/backup-jobs.js'))
        source='(function(){'+source+';Object.assign(globalThis,{'+','.join(exported)+'});})();'
    parts.append(source)
bundle='\n'.join(parts)
# stub IndexedDB with asynchronous request fulfillment
polyfill='''
const memory=new Map();const memoryLocal=new Map();
document.startViewTransition=undefined;
window.Worker=undefined;
Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>memoryLocal.get(k)||null,setItem:(k,v)=>memoryLocal.set(k,String(v)),removeItem:k=>memoryLocal.delete(k)}});
function requestResult(result,tx){const req={addEventListener(){}};setTimeout(()=>{req.result=result;req.onsuccess&&req.onsuccess({target:req});setTimeout(()=>{for(const fn of tx._listeners?.complete||[])fn();tx.oncomplete&&tx.oncomplete()},0)},5);return req}
const fakeDB={objectStoreNames:{contains:k=>true},createObjectStore(k){},transaction(name,mode){const tx={_listeners:{},addEventListener(type,fn){(this._listeners[type]??=[]).push(fn)},objectStore(n){return{getAll:()=>requestResult([...memory.values()],tx),get:(id)=>requestResult(memory.get(id),tx),put:(x)=>{memory.set(x.id,x);return requestResult(x.id,tx)},delete:(id)=>{memory.delete(id);return requestResult(undefined,tx)}}}};return tx}};
Object.defineProperty(window,'indexedDB',{configurable:true,value:{open:()=>{const req={};setTimeout(()=>{req.result=fakeDB;req.onupgradeneeded?.();req.onsuccess?.()},6);return req}}});
'''
html=f'<!doctype html><html lang="en"><head><base href="{BASE}"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>{(PROJECT/"styles.css").read_text(encoding="utf-8")}</style></head><body><div id="app"></div></body></html>'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path=CHROMIUM if Path(CHROMIUM).exists() or shutil.which(CHROMIUM) else None,args=['--no-sandbox'])
    errors=[]
    context=b.new_context(viewport={'width':1440,'height':920}, device_scale_factor=1,accept_downloads=True)
    page=context.new_page()
    def serve_test_font(route):
        print('PDF FONT ROUTE',route.request.url,flush=True)
        name=Path(route.request.url.split('/')[-1]).name
        route.fulfill(path=str(PROJECT/'assets'/'fonts'/name),headers={'Access-Control-Allow-Origin':'*'})
    page.route('**/InvoicePico/assets/fonts/*.ttf',serve_test_font)
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(html)
    page.add_script_tag(content=polyfill+'\n'+bundle)
    page.wait_for_timeout(600)
    print('LANDING H1',page.locator('h1').first.inner_text() if page.locator('h1').count() else None)
    if not page.locator('[data-interface-language]').count(): print('BOOT ERRORS',errors,'BODY',page.locator('body').inner_text()[:800])
    if page.locator('.boot h1').count():
        print('INITIALIZATION ERROR',page.locator('.boot').inner_text(),errors)
        b.close();raise SystemExit(1)
    reveal_control(page.locator('[data-interface-language]')).select_option('fi')
    assert page.locator('html').get_attribute('lang')=='fi'
    assert page.evaluate("localStorage.getItem('invoicepico_interface_language')")=='fi'
    assert page.locator('a[href="#/legal/terms"]').count()==1
    for slug in ['terms','privacy','data-backups','billing','consumer-rights','cookies-storage','responsible-computing','company']:
        page.evaluate(f"() => goto('/legal/{slug}')")
        page.wait_for_timeout(120)
        assert page.locator('.legal-document h1').count()==1, f'Public legal route did not render: {slug}'
        source_label=page.evaluate("t('Authoritative source: English','fi')")
        assert source_label in page.locator('.legal-meta').inner_text()
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Legal desktop page overflows: {slug}'
        if slug=='privacy': page.screenshot(path=str(OUT/'invoicepico_legal_desktop.png'),full_page=True)
    reveal_control(page.locator('.legal-footer a[data-action="scroll"][data-target="pricing"]')).click()
    page.wait_for_timeout(250)
    assert page.locator('#pricing').count()==1, 'Legal footer pricing link did not return to landing section'
    page.evaluate("() => goto('/privacy')")
    page.wait_for_timeout(150)
    assert page.locator('.legal-document h1').inner_text()=='Privacy Policy'
    page.evaluate("() => goto('/withdrawal')")
    page.wait_for_timeout(120)
    assert page.get_by_text('This page does not submit a request or create a receipt.').count()==1
    assert page.locator('.legal-document h1').count()==1 and page.locator('.legal-document h1').inner_text()!='Withdrawal & cancellation'
    page.keyboard.press('Tab')
    assert page.evaluate("document.activeElement.classList.contains('skip-link')"), 'Keyboard skip link did not receive focus'
    page.keyboard.press('Enter')
    assert page.evaluate("document.activeElement.id === 'page-content'"), 'Skip link did not move focus to main content'
    page.evaluate("() => goto('/')")
    page.wait_for_timeout(180)
    page.screenshot(path=str(OUT/'invoicepico_landing.png'),full_page=True)
    # call route through URL hash rather than navigate to external site
    page.evaluate("() => goto('/signin')")
    page.wait_for_timeout(450)
    print('SIGN IN',page.get_by_text('Welcome to InvoicePico.').count(),page.url)
    assert page.locator('html').get_attribute('lang')=='fi'
    assert page.evaluate("localStorage.getItem('invoicepico_interface_language')")=='fi'
    reveal_control(page.locator('[data-action="open-demo"][data-plan="advanced"]')).click()
    page.wait_for_timeout(650)
    print('DASHBOARD',page.get_by_text('Good to see you.').count(),page.url)
    assert page.locator('[data-interface-language]').input_value()=='fi'
    page.evaluate("() => goto('/app/settings')");page.wait_for_timeout(200)
    assert page.locator('[data-company-logo]').count()==1
    assert page.locator('[name="documentAccent"]').count()==1
    assert page.locator('[name="workspaceAccent"]').count()==0
    page.evaluate("() => goto('/app/billing')");page.wait_for_timeout(150)
    reveal_control(page.locator('[data-action="switch-demo-plan"][data-plan="simple"]')).click();page.wait_for_timeout(150)
    page.evaluate("() => goto('/app/settings')");page.wait_for_timeout(150)
    assert page.locator('[data-company-logo]').count()==0
    assert page.locator('[name="documentAccent"]').count()==0
    page.evaluate("() => goto('/app/billing')");page.wait_for_timeout(150)
    reveal_control(page.locator('[data-action="switch-demo-plan"][data-plan="entrepreneur"]')).click();page.wait_for_timeout(150)
    page.evaluate("() => goto('/app/settings')");page.wait_for_timeout(150)
    assert page.locator('[data-company-logo]').count()==1
    assert page.locator('[name="logoSize"]').count()==1
    assert page.locator('[name="workspaceAccent"]').count()==1
    page.evaluate("() => goto('/app/billing')");page.wait_for_timeout(150)
    reveal_control(page.locator('[data-action="switch-demo-plan"][data-plan="advanced"]')).click();page.wait_for_timeout(150)
    page.evaluate("() => goto('/app/legal')");page.wait_for_timeout(200)
    assert page.locator('.release-readiness').count()==1
    release_label=page.evaluate("t('Commercial release: {status}','fi',{status:t('BLOCKED','fi')})")
    assert page.get_by_text(release_label).count()==1
    page.evaluate("() => goto('/app/dashboard')");page.wait_for_timeout(200)
    page.screenshot(path=str(OUT/'invoicepico_dashboard.png'),full_page=True)
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
    page.wait_for_timeout(500)
    print('EDITOR',page.get_by_text('Document details').count(),page.url)
    assert page.evaluate('currentDoc().brandingSnapshot.plan')=='advanced'
    reveal_control(page.locator('[data-doc-field="documentLanguage"]')).select_option('de')
    assert page.evaluate('currentDoc().documentLanguage')=='de'
    reveal_control(page.locator('[data-interface-language]')).select_option('en')
    assert page.evaluate('currentDoc().documentLanguage')=='de'
    reveal_control(page.locator('[data-client-picker]')).select_option('demo-advanced-c2')
    page.wait_for_timeout(300)
    reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Premium consulting service')
    reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('123.45')
    reveal_control(page.locator('[data-line="0"][data-lfield="taxRate"]')).fill('25.5')
    page.wait_for_timeout(800)
    print('TOTAL',page.locator('#editor-totals').inner_text()[:100])
    page.screenshot(path=str(OUT/'invoicepico_editor.png'),full_page=True)
    pdf_info=page.evaluate('''async () => {let d=currentDoc();let data=await generatePdf(d,ws.org,ws.plan);return {size:data.size,type:data.type,number:d.number,errors:validateDocument(d,ws.org)}}''')
    print('PDF info',pdf_info)
    raw_pdf=page.evaluate('''async () => Array.from(new Uint8Array(await (await generatePdf(currentDoc(),currentDoc().sellerSnapshot||ws.org,ws.plan)).arrayBuffer()))''')
    (OUT/'invoicepico_test_invoice.pdf').write_bytes(bytes(raw_pdf))
    print('PDF saved for pdfinfo:',len(raw_pdf))
    long_pdf=page.evaluate('''async () => {const d=structuredClone(currentDoc());d.lines=Array.from({length:32},(_,i)=>({id:'line'+i,description:'Web application consultation phase '+(i+1)+' with full documentation and review',quantity:1,unit:'hours',price:85,taxRate:25.5,discount:0}));return Array.from(new Uint8Array(await (await generatePdf(d,ws.org,ws.plan)).arrayBuffer()))}''')
    (OUT/'invoicepico_test_long_invoice.pdf').write_bytes(bytes(long_pdf))
    print('LONG PDF bytes',len(long_pdf))
    page.evaluate("() => goto('/app/scan')")
    page.wait_for_timeout(300)
    reveal_control(page.locator('#scan-text')).fill('Acme Ltd\nBusiness Avenue 10\ncontact@acme.com\nVAT GB123456789')
    reveal_control(page.get_by_role('button',name='Extract fields from text')).click()
    print('SCAN',page.locator('[data-form="scanned-contact"] input[name="name"]').input_value())
    for width in [320,375,390,430,768,1024,1440]:
        page.set_viewport_size({'width':width,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), f'Smart Scan overflows at {width}px'
    page.set_viewport_size({'width':1440,'height':920})
    page.evaluate("() => goto('/app/backups')")
    page.wait_for_timeout(350)
    print('BACKUP',page.locator('[data-form="backup-export"]').count())
    page.evaluate("() => goto('/app/billing')")
    page.wait_for_timeout(350)
    print('BILLING banner',page.get_by_text('Explore the product. No surprise charges.').count())
    assert page.get_by_text('not for sale').count()==3
    ack=page.locator('[data-form="legal-acknowledgement"]')
    assert ack.count()==1
    assert ack.locator('[data-action="record-local-ack"]').is_disabled()
    assert ack.locator('button[aria-disabled="true"]').is_disabled()
    reveal_control(ack.locator('[name="termsAccepted"]')).check()
    reveal_control(ack.locator('[name="privacyAcknowledged"]')).check()
    assert ack.locator('[data-action="record-local-ack"]').is_enabled()
    assert ack.locator('button[aria-disabled="true"]').is_disabled()
    reveal_control(ack.locator('[data-action="record-local-ack"]')).click()
    page.wait_for_timeout(100)
    assert page.evaluate("JSON.parse(localStorage.getItem('invoicepico_legal_acknowledgements'))[0].recordType")=='local-preview-only'
    assert page.evaluate("JSON.parse(localStorage.getItem('invoicepico_legal_acknowledgements'))[0].tamperResistant") is False
    page.evaluate("() => goto('/app/settings')");page.wait_for_timeout(250)
    page.evaluate("() => {window.__confirmCalled=false;window.confirm=()=>{window.__confirmCalled=true;return false}}")
    reveal_control(page.locator('[data-action="delete-workspace"]')).click()
    assert page.evaluate('window.__confirmCalled')
    assert page.evaluate("!!localStorage.getItem('invoicepico_active')")
    print('ERRORS',errors[:20])
    # mobile separate browser with independent fake storage
    mc=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mp=mc.new_page();mp.set_content(html);mp.add_script_tag(content=polyfill+'\n'+bundle);mp.wait_for_timeout(500)
    mp.evaluate("() => goto('/signin')");mp.wait_for_timeout(350)
    reveal_control(mp.get_by_role('button',name='Entrepreneur · test workspace')).click();mp.wait_for_timeout(500)
    mp.screenshot(path=str(OUT/'invoicepico_mobile.png'),full_page=True)
    print('MOBILE width overflow',mp.evaluate('document.documentElement.scrollWidth > window.innerWidth'))
    print('MOBILE nav',mp.locator('.mobile-nav a').count())
    mp.evaluate("() => goto('/legal/privacy')");mp.wait_for_timeout(250)
    assert mp.locator('.legal-document h1').inner_text()=='Privacy Policy'
    mp.screenshot(path=str(OUT/'invoicepico_legal_mobile.png'),full_page=True)
    print('MOBILE legal width overflow',mp.evaluate('document.documentElement.scrollWidth > window.innerWidth'))
    mp.evaluate("() => goto('/withdrawal')");mp.wait_for_timeout(200)
    assert mp.get_by_role('heading',name='Withdrawal & cancellation').count()==1
    assert mp.evaluate('document.documentElement.scrollWidth <= innerWidth')
    mp.evaluate("() => goto('/app/dashboard')");mp.wait_for_timeout(350)
    reveal_control(mp.locator('[data-action="new-doc"][data-kind="payslip"]').last).click();mp.wait_for_timeout(650)
    print('PAYROLL editor',mp.get_by_text('Employee & pay period').count(), 'overflow',mp.evaluate('document.documentElement.scrollWidth > window.innerWidth'))
    mp.screenshot(path=str(OUT/'invoicepico_mobile_editor.png'),full_page=True)
    mc.close();context.close();b.close()
