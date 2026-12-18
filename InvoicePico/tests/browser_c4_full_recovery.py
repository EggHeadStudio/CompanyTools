"""Final actual transaction history + real offline encrypted files, independent Node/PDF checks."""
import base64,json,os,re,subprocess,tempfile,threading,uuid
from contextlib import contextmanager
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c4';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
source=(ROOT/'tests/c4_scenario.mjs').read_text(encoding='utf-8');source=re.sub(r'^import .*?;\s*$','',source,flags=re.M).replace('export async function','async function')
SEED="async plan=>{const db=await import('./src/db.js');const {createWorkspace,makeDocument,transitionQuoteStatus,calculateInvoiceFinancialSummary,calculateDocument}=await import('./src/model.js');const {createRecurringTemplate}=await import('./src/recurring-invoices.js');"+source+";return createC4Scenario(db,plan)}"
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
# Native modules and SW precaching issue concurrent cold connections; the test
# fixture should accept the same queue as the repository-root test server.
ThreadingHTTPServer.request_queue_size=128
@contextmanager
def published_site():
    with tempfile.TemporaryDirectory(prefix='c4-published-') as temp:
        root=Path(temp);subprocess.run(['node',str(ROOT.parent/'scripts/build-static.mjs'),str(root/'CompanyTools')],check=True,capture_output=True)
        assert not list(root.rglob('*.ipbackup')) and not (root/'CompanyTools/CompanyToolsCore/tests').exists()
        server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        try:yield f'http://127.0.0.1:{server.server_port}/CompanyTools/InvoicePico/'
        finally:server.shutdown();thread.join(timeout=3);server.server_close()
READ="async()=>JSON.parse(JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))))"
ALL="async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())"
def owned(value,new_id):
    if isinstance(value,list):return [owned(x,new_id) for x in value]
    if isinstance(value,dict):return {key:new_id if key=='workspaceId' else owned(x,new_id) for key,x in value.items()}
    return value
def run(browser,base,plan,environment):
    context=browser.new_context(accept_downloads=True,reduced_motion='reduce',viewport={'width':1440,'height':1000});page=context.new_page();errors=[];uploads=[];logs=[];failed_requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:uploads.append(r.url) if r.method!='GET' else None);page.on('console',lambda m:logs.append(m.text))
    page.on('requestfailed',lambda r:failed_requests.append({'url':r.url,'failure':r.failure}))
    try:
        page.goto(base);reveal_control(page.locator('[data-interface-language]')).select_option('en')
    except Exception:
        diagnostic={'environment':environment,'plan':plan,'url':page.url,'pageErrors':errors,'console':logs[-12:],'failedRequests':failed_requests[-16:],'body':page.locator('body').inner_text()}
        print('INITIAL STARTUP DIAGNOSTIC',json.dumps(diagnostic),flush=True)
        raise
    page.evaluate("location.hash='#/signin'");reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click();page.wait_for_url('**/#/app/dashboard')
    seed=page.evaluate(SEED,plan);page.evaluate("id=>localStorage.setItem('invoicepico_active',id)",seed['workspace']['id']);page.reload();page.wait_for_selector('main#page-content')
    try:page.wait_for_function('!!navigator.serviceWorker.controller')
    except Exception:
        diagnostic=page.evaluate("async()=>({url:location.href,controller:!!navigator.serviceWorker.controller,registrations:(await navigator.serviceWorker.getRegistrations()).map(r=>({scope:r.scope,active:r.active?.state,waiting:r.waiting?.state,installing:r.installing?.state})),caches:await caches.keys()})")
        print('SW STARTUP DIAGNOSTIC',json.dumps({'environment':environment,'plan':plan,'state':diagnostic,'pageErrors':errors,'console':logs[-12:],'failedRequests':failed_requests[-16:]}),flush=True);raise
    page.evaluate('()=>navigator.serviceWorker.ready');context.set_offline(True)
    page.evaluate("async()=>{const d=await import('./src/db.js');const w=await d.readWorkspace(localStorage.getItem('invoicepico_active'));await d.recordInvoicePayment(w.id,'c4-invoice',{operationId:'c4-offline-cash',amountMinorUnits:5000,currency:'EUR',paymentDate:'2026-12-16',method:'bankTransfer'})}")
    page.reload();page.wait_for_selector('main#page-content');page.evaluate("location.hash='#/app/backups'");page.wait_for_selector('#backup-export-password');before=page.evaluate(READ);password='C4-synthetic-'+str(uuid.uuid4());reveal_control(page.locator('#backup-export-password')).fill(password);reveal_control(page.locator('#backup-export-confirm')).fill(password)
    with page.expect_download() as downloaded:reveal_control(page.locator('[data-form="backup-export"] button[value="download"]')).click()
    with tempfile.TemporaryDirectory(prefix='c4-file-') as temp:
        file=Path(temp)/'synthetic.ipbackup';downloaded.value.save_as(str(file));env=os.environ.copy();env['C4_SYNTHETIC_PASSWORD']=password
        independent=json.loads(subprocess.run(['node',str(ROOT/'tests/c4_independent_decrypt.mjs'),str(file)],env=env,capture_output=True,text=True,check=True).stdout)
        assert independent['counts']['payments']==5 and independent['counts']['credits']==3 and independent['counts']['generated']==1
        page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0");db_before=page.evaluate(ALL);prefs_before=page.evaluate('JSON.stringify(localStorage)')
        reveal_control(page.locator('#backup-file')).set_input_files(str(file));reveal_control(page.locator('#backup-import-password')).fill(password);reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click();page.wait_for_selector('[data-action="confirm-backup-restore"]')
        assert page.evaluate(ALL)==db_before and page.evaluate('JSON.stringify(localStorage)')==prefs_before
        reveal_control(page.locator('[data-action="confirm-backup-restore"]')).click();page.wait_for_url('**/#/app/dashboard');after=page.evaluate(READ);assert after['id']!=before['id']
        for field in ['documents','paymentLedger','creditAllocations','paymentReminders','recurringTemplates','clients','catalog']:
            if after[field]!=owned(before[field],after['id']):
                (OUT/'restore-comparison-debug.json').write_text(json.dumps({'field':field,'before':owned(before[field],after['id']),'after':after[field]},indent=2),encoding='utf-8');raise AssertionError(field)
        state=page.evaluate("""async()=>{const d=await import('./src/db.js'),m=await import('./src/model.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active')),invoice=w.documents.find(x=>x.id==='c4-invoice'),s=m.calculateInvoiceFinancialSummary(invoice,w.paymentLedger,w.creditAllocations,w.documents,w.id);return {total:s.totalMinorUnits,paid:s.paidMinorUnits,credit:s.creditAppliedMinorUnits,outstanding:s.outstandingMinorUnits,reminder:w.paymentReminders[0].outstandingMinorUnits,generated:w.recurringTemplates[0].generatedPeriods.length,converted:w.documents.filter(x=>x.sourceQuoteId==='c4-quote').length}}""")
        assert state=={'total':100000,'paid':35000,'credit':10000,'outstanding':55000,'reminder':65000,'generated':1,'converted':1},state
        page.evaluate("location.hash='#/app/doc/c4-invoice'");page.wait_for_selector('.invoice-payment-card');assert not page.evaluate('!!globalThis.__c4Xss');page.reload();page.wait_for_selector('.invoice-payment-card');assert page.evaluate(READ)==after
        pdf=page.evaluate("""async()=>{const d=await import('./src/db.js'),p=await import('./src/pdf.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active')),doc=w.documents.find(x=>x.id==='c4-invoice'),b=await p.generatePdf(doc,doc.sellerSnapshot,w.plan,w.settings.locale,w.settings),bytes=new Uint8Array(await b.arrayBuffer());let s='';for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(s)}""")
        text=''.join(p.get_text() for p in fitz.open(stream=base64.b64decode(pdf),filetype='pdf'));assert 'INV-C4-1' in text and 'C4 searchable Ää service' in text
        privacy=page.evaluate("""async password=>{const db=await import('./src/db.js'),all=await db.listWorkspaces(),canary=all.find(w=>w.id===localStorage.getItem('invoicepico_active')).org.name;let cached=false;for(const key of await caches.keys())for(const request of await (await caches.open(key)).keys()){const text=await (await (await caches.open(key)).match(request)).text();if(text.includes(password)||text.includes(canary))cached=true}return {cached,passwordStored:JSON.stringify(all).includes(password)||JSON.stringify(localStorage).includes(password),passwordUrl:location.href.includes(password),health:(await db.checkStorageHealth()).readable}}""",password)
        assert privacy=={'cached':False,'passwordStored':False,'passwordUrl':False,'health':True},privacy;assert not any(password in line for line in logs)
    assert not errors,errors;assert not uploads,uploads;context.close();return {'environment':environment,'plan':plan,'independentNodeDecryption':True,'exactHistory':True,'fileOnlyNoWrites':True,'offlinePaymentExportVerifyRestorePdfHealth':True,'noPasswordOrBusinessCache':True,'state':state,'pageErrors':errors}
with sync_playwright() as p,published_site() as published:
    engines={name:{'available':Path(getattr(p,name).executable_path).exists(),'result':'NOT TESTED'} for name in ['chromium','firefox','webkit']}
    browser=p.chromium.launch(headless=True);results=[]
    for environment,base in [('development',BASE),('published',published)]:
        for plan in ['simple','advanced','entrepreneur']:
            results.append(run(browser,base,plan,environment));print('PASS C.4 offline full recovery',environment,plan,flush=True)
    engines['chromium']['result']='PASS';browser.close();(OUT/'full-recovery.json').write_text(json.dumps({'engines':engines,'workflows':results,'physicalDeviceTesting':False},indent=2),encoding='utf-8')
