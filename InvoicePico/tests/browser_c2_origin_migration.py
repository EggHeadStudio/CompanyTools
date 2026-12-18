"""Manual encrypted file portability between genuinely different browser origins."""
import base64,json,shutil,tempfile,threading,subprocess
from contextlib import contextmanager
from functools import partial
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from pathlib import Path
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
@contextmanager
def serve(root):
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield f'http://127.0.0.1:{server.server_port}'
    finally:server.shutdown();thread.join(timeout=3);server.server_close()
with tempfile.TemporaryDirectory(prefix='invoicepico-c2-origin-') as temp:
    temp=Path(temp);published=temp/'site-b/CompanyTools/InvoicePico';subprocess.run(['node',str(ROOT.parent/'scripts/build-static.mjs'),str(temp/'site-b/CompanyTools')],check=True)
    with serve(ROOT.parent) as origin_a,serve(temp/'site-b') as origin_b,sync_playwright() as p:
        assert origin_a!=origin_b
        browser=p.chromium.launch(headless=True);context=browser.new_context(accept_downloads=True,reduced_motion='reduce');a=context.new_page();b=context.new_page();errors=[];a.on('pageerror',lambda e:errors.append(str(e)));b.on('pageerror',lambda e:errors.append(str(e)))
        url_a=origin_a+'/InvoicePico/';url_b=origin_b+'/CompanyTools/InvoicePico/'
        a.goto(url_a);reveal_control(a.locator('[data-interface-language]')).select_option('en');a.evaluate("location.hash='#/signin'");reveal_control(a.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();a.wait_for_url('**/#/app/dashboard')
        a.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),db=await import('./src/db.js');const w=f.c2Fixture();await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}");a.reload();a.wait_for_selector('main#page-content');a.evaluate("location.hash='#/app/backups'");a.wait_for_selector('#backup-export-password')
        password=a.evaluate("async()=>(await import('./tests/c2_fixture.mjs')).C2_PASSWORD");reveal_control(a.locator('#backup-export-password')).fill(password);reveal_control(a.locator('#backup-export-confirm')).fill(password)
        with a.expect_download() as downloaded:reveal_control(a.locator('[data-form="backup-export"] button[value="download"]')).click()
        file=temp/'manual-transfer.ipbackup';downloaded.value.save_as(str(file));a.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0");original=a.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace('c2-fixture'))")
        b.goto(url_b)
        try:reveal_control(b.locator('[data-interface-language]')).select_option('en')
        except Exception:
            diagnostic={'originB':url_b,'pageErrors':errors,'body':b.locator('body').inner_text()[:600]}
            (ROOT/'docs/evidence/c4/origin-migration-startup-diagnostic.json').write_text(json.dumps(diagnostic,indent=2),encoding='utf-8');print(json.dumps(diagnostic),flush=True);raise
        b.evaluate("location.hash='#/signin'");reveal_control(b.locator('[data-action="open-demo"][data-plan="simple"]')).click();b.wait_for_url('**/#/app/dashboard')
        assert b.evaluate("async()=>await (await import('./src/db.js')).readWorkspace('c2-fixture')") is None,'Origin B directly read A workspace'
        assert a.evaluate("async()=>!!await (await import('./src/db.js')).readWorkspace('c2-fixture')")
        before=b.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())");active=b.evaluate("localStorage.getItem('invoicepico_active')")
        b.evaluate("location.hash='#/app/backups'");b.wait_for_selector('#backup-file');reveal_control(b.locator('#backup-file')).set_input_files(str(file));reveal_control(b.locator('#backup-import-password')).fill(password);reveal_control(b.locator('[data-form="backup-import"] button[type="submit"]')).click();b.wait_for_selector('[data-action="confirm-backup-restore"]')
        assert b.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())")==before;assert b.evaluate("localStorage.getItem('invoicepico_active')")==active
        if b.locator('#backup-review-ack').count():reveal_control(b.locator('#backup-review-ack')).check()
        reveal_control(b.locator('[data-action="confirm-backup-restore"]')).click();b.wait_for_url('**/#/app/dashboard');restored_id=b.evaluate("localStorage.getItem('invoicepico_active')");assert restored_id!='c2-fixture'
        state=b.evaluate("async()=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active')),s=m.calculateInvoiceFinancialSummary(w.documents.find(d=>d.id==='invoice-issued'),w.paymentLedger,w.creditAllocations,w.documents,w.id);return {workspace:w,balance:s.outstandingMinorUnits,paid:s.paidMinorUnits,credits:s.creditAppliedMinorUnits}}")
        assert (state['balance'],state['paid'],state['credits'])==(65000,25000,10000);assert len(state['workspace']['documents'])==7;assert len(state['workspace']['paymentLedger'])==3;assert len(state['workspace']['creditAllocations'])==3;assert state['workspace']['documents'][0]['paymentReference']['value']=='559582243294671'
        assert a.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace('c2-fixture'))")==original
        a.reload();a.wait_for_selector('main#page-content');assert a.evaluate("localStorage.getItem('invoicepico_active')")=='c2-fixture'
        pdf=b.evaluate("async()=>{const db=await import('./src/db.js'),p=await import('./src/pdf.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active'));const blob=await p.generatePdf(w.documents[0],w.documents[0].sellerSnapshot,w.plan,w.settings.locale,w.settings),bytes=new Uint8Array(await blob.arrayBuffer());let s='';for(let i=0;i<bytes.length;i+=8192)s+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(s)}")
        doc=fitz.open(stream=base64.b64decode(pdf),filetype='pdf');assert 'INV-C2-1' in ''.join(page.get_text() for page in doc)
        assert not b.evaluate("p=>Object.values(localStorage).some(v=>v.includes(p))",password)
        b.wait_for_function('!!navigator.serviceWorker.controller');context.set_offline(True);b.reload(wait_until='domcontentloaded');b.wait_for_selector('main#page-content');restored=b.evaluate("async()=>await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))");assert restored==state['workspace'];context.set_offline(False)
        assert not errors,errors
        out=ROOT/'docs/evidence/c2';out.mkdir(parents=True,exist_ok=True);(out/'origin-migration.json').write_text(json.dumps({'differentOrigins':True,'originAPath':'/InvoicePico/','originBPath':'/CompanyTools/InvoicePico/','directDatabaseAccessDenied':True,'fileOnlyNoWrites':True,'explicitRestore':True,'sourcePreserved':True,'outstandingMinorUnits':65000,'searchablePdf':True,'offlineRestart':True,'pageErrors':errors},indent=2),encoding='utf-8');print('PASS two distinct origins: explicit encrypted file transfer, isolation, financial history, PDF and offline restart');browser.close()
