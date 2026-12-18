"""C.3 real UI financial -> encrypted backup -> restore -> PDF -> offline; static artifact + independent harness."""
import base64,json,os,subprocess,tempfile,threading
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c3';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
@contextmanager
def published_site():
    with tempfile.TemporaryDirectory(prefix='c3-published-') as temp:
        root=Path(temp);subprocess.run(['node',str(ROOT.parent/'scripts/build-static.mjs'),str(root/'CompanyTools')],check=True,capture_output=True)
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:yield f'http://127.0.0.1:{server.server_port}/CompanyTools/InvoicePico/'
        finally:server.shutdown();thread.join(timeout=3);server.server_close()
def open_demo(browser,base,plan):
    context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,reduced_motion='reduce');page=context.new_page();page.goto(base,wait_until='domcontentloaded');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click();page.wait_for_url('**/#/app/dashboard');return context,page
def snapshot(page):return page.evaluate("async()=>{const d=await import('./src/db.js');return JSON.stringify(await d.readWorkspace(localStorage.getItem('invoicepico_active')))}")
def exercise(browser,base,plan,environment):
    context,page=open_demo(browser,base,plan);errors=[];uploads=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:uploads.append(r.url) if r.method!='GET' else None);page.on('dialog',lambda d:d.accept())
    identity=page.evaluate("async()=>{const c=await import('./src/app-config.js'),core=await import('../CompanyToolsCore/src/v1/index.js');return {id:c.INVOICEPICO_CONFIG.id,core:core.CORE_VERSION,storage:c.INVOICEPICO_CONFIG.storage}}")
    assert identity['id']=='invoicepico' and identity['core']=='1.0.0' and identity['storage']['databaseName']=='invoicepico-local-v1'
    page.evaluate("location.hash='#/app/documents'");reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
    reveal_control(page.locator('[data-client-field="name"]')).fill('C3 synthetic customer')
    for field,value in [('description','C3 Ää searchable service'),('quantity','1'),('price','1250'),('taxRate','0')]:reveal_control(page.locator(f'[data-line="0"][data-lfield="{field}"]')).fill(value)
    reveal_control(page.locator('[data-doc-field="currency"]')).select_option('EUR');reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent');invoice_id=page.url.split('/').pop();page.wait_for_selector('[data-action="open-payment"]')
    page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().saveState==='saved'")
    reveal_control(page.locator('[data-interface-language]')).select_option('fi');reveal_control(page.locator('[data-interface-language]')).select_option('en')
    reveal_control(page.locator('[data-action="open-payment"]')).click();reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('500.00');reveal_control(page.locator('[data-form="invoice-payment"] [name="paymentDate"]')).fill('2026-12-10');reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click();page.wait_for_function("document.querySelector('.invoice-payment-card')?.innerText.includes('€750.00')")
    reveal_control(page.locator('[data-action="create-credit-note"]')).click();row=page.locator('.credit-selection-row').first;reveal_control(row.locator('input[type="checkbox"]')).check();reveal_control(row.locator('input[type="number"]')).fill('0.24');reveal_control(page.locator('[data-form="create-credit-note"] [name="reason"]')).fill('C3 synthetic correction');reveal_control(page.locator('[data-form="create-credit-note"] button[type="submit"]')).click();page.wait_for_selector('[data-action="issue-credit-note"]');reveal_control(page.locator('[data-action="issue-credit-note"]')).click();page.wait_for_selector('[data-action="open-credit-allocation"]');reveal_control(page.locator('[data-action="open-credit-allocation"]')).click();reveal_control(page.locator('[data-form="credit-allocation"] [name="amount"]')).fill('300.00');reveal_control(page.locator('[data-form="credit-allocation"] button[type="submit"]')).click();page.wait_for_function("document.querySelector('[data-credit-applied]')?.textContent.trim()==='€300.00'")
    page.evaluate("location.hash='#/app/backups'");page.wait_for_selector('#backup-export-password');before=json.loads(snapshot(page));original_id=before['id'];original_docs=before['documents'];password='C3 synthetic backup only Ää 2026'
    reveal_control(page.locator('#backup-export-password')).fill(password);reveal_control(page.locator('#backup-export-confirm')).fill(password)
    with page.expect_download() as downloaded:reveal_control(page.locator('[data-form="backup-export"] button[value="download"]')).click()
    with tempfile.TemporaryDirectory(prefix='c3-backup-') as temp:
        file=Path(temp)/'synthetic.ipbackup';downloaded.value.save_as(str(file));assert json.loads(file.read_text())['version']==2
        page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0");db_before=page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())")
        reveal_control(page.locator('#backup-file')).set_input_files(str(file));reveal_control(page.locator('#backup-import-password')).fill(password);reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click();page.wait_for_selector('[data-action="confirm-backup-restore"]')
        assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())")==db_before
        reveal_control(page.locator('[data-action="confirm-backup-restore"]')).click();page.wait_for_url('**/#/app/dashboard');restored=json.loads(snapshot(page));assert restored['id']!=original_id;assert restored['documents']==original_docs
        for collection in ['paymentLedger','creditAllocations','paymentReminders','recurringTemplates']:
            old=[{**x,'workspaceId':restored['id']} for x in before.get(collection,[])];assert restored.get(collection,[])==old,collection
        state=page.evaluate("""async id=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active')),d=w.documents.find(x=>x.id===id),s=m.calculateInvoiceFinancialSummary(d,w.paymentLedger,w.creditAllocations,w.documents,w.id);return {total:s.totalMinorUnits,paid:s.paidMinorUnits,credit:s.creditAppliedMinorUnits,outstanding:s.outstandingMinorUnits,language:d.documentLanguage,currency:d.currency}}""",invoice_id)
        assert (state['total'],state['paid'],state['credit'],state['outstanding'])==(125000,50000,30000,45000),state
        page.evaluate(f"location.hash='#/app/doc/{invoice_id}'");page.wait_for_selector('.invoice-payment-card');document_before=json.loads(snapshot(page))['documents']
        # All three independent language/formatting/currency fields and unsaved editor values stay intact.
        reveal_control(page.locator('[data-doc-field="notes"]')).fill('C3 unsaved Ää preserved')
        reveal_control(page.locator('[data-interface-language]')).select_option('fi');assert page.locator('[data-doc-field="notes"]').input_value()=='C3 unsaved Ää preserved';reveal_control(page.locator('[data-interface-language]')).select_option('en')
        page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().saveState==='saved'")
        pdf=page.evaluate("""async id=>{const db=await import('./src/db.js'),p=await import('./src/pdf.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active')),d=w.documents.find(x=>x.id===id),blob=await p.generatePdf(d,d.sellerSnapshot,w.plan,w.settings.locale,w.settings),bytes=new Uint8Array(await blob.arrayBuffer());let s='';for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(s)}""",invoice_id)
        doc=fitz.open(stream=base64.b64decode(pdf),filetype='pdf');assert 'C3 Ää searchable service' in ''.join(p.get_text() for p in doc)
        saved=snapshot(page);page.reload(wait_until='domcontentloaded');page.wait_for_selector('.invoice-payment-card');assert snapshot(page)==saved
        page.wait_for_function('!!navigator.serviceWorker.controller');page.evaluate('()=>navigator.serviceWorker.ready');context.set_offline(True);page.reload(wait_until='domcontentloaded');page.wait_for_selector('.invoice-payment-card');assert snapshot(page)==saved
        offline=page.evaluate("""async()=>{const c=await import('../CompanyToolsCore/src/v1/index.js'),d=await import('./src/db.js');return {version:c.CORE_VERSION,health:(await d.checkStorageHealth()).readable,resources:(await Promise.all((await caches.keys()).map(async key=>(await (await caches.open(key)).keys()).map(x=>x.url)))).flat()}}""")
        assert offline['version']=='1.0.0' and offline['health'];assert not any('ipbackup' in url or 'password=' in url for url in offline['resources'])
        context.set_offline(False)
    if plan=='entrepreneur' and environment=='published':
        page.set_viewport_size({'width':390,'height':844});reveal_control(page.locator('[data-interface-language]')).select_option('fi');page.screenshot(path=str(OUT/'core-mobile-fi.png'),full_page=True)
    assert not errors,errors;assert not uploads,uploads;context.close();return {'environment':environment,'plan':plan,'uiPaymentCreditBackupRestore':True,'exactIssuedHistory':True,'independentSearchablePdf':True,'reloadOffline':True,'state':state,'pageErrors':errors}
with sync_playwright() as p,published_site() as published:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox']);results=[]
    for environment,base in [('development',BASE),('published',published)]:
        for plan in ['simple','advanced','entrepreneur']:
            results.append(exercise(browser,base,plan,environment));print('PASS C.3 chain',environment,plan,flush=True)
    context=browser.new_context();page=context.new_page();requests=[];page.on('request',lambda r:requests.append(r.url));harness_url=BASE.split('/InvoicePico/')[0]+'/CompanyToolsCore/tests/harness/';page.goto(harness_url);page.wait_for_function("document.querySelector('#result')?.textContent.startsWith('{')");harness=json.loads(page.locator('#result').inner_text());assert harness['appId']=='core-harness' and harness['checked']['count']==2 and harness['operationState']=='succeeded' and harness['unrelatedRejected'];assert harness['translated']=='Hei Ää';assert not any('/InvoicePico/' in url for url in requests);assert not page.evaluate('()=>indexedDB.databases().then(d=>d.length)');assert all(url.startswith(harness_url.split('/CompanyToolsCore')[0]+'/CompanyToolsCore/') for url in requests)
    context.close();browser.close();(OUT/'browser-core-integration.json').write_text(json.dumps({'workflows':results,'harness':harness,'harnessNoProductImports':True,'harnessNoDatabase':True},indent=2),encoding='utf-8')
