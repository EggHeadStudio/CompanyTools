"""Measured isolated 25/1000/10000-record storage/PDF/restart; C.2 worker timings rerun separately."""
import json,os,time
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c4';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True);results=[]
    for size in [25,1000,10000]:
        context=browser.new_context(reduced_motion='reduce');page=context.new_page();page_errors=[];failed_requests=[];console_errors=[]
        page.on('pageerror',lambda e:page_errors.append(str(e)));page.on('requestfailed',lambda r:failed_requests.append({'url':r.url,'failure':r.failure}));page.on('console',lambda m:console_errors.append(m.text) if m.type=='error' else None)
        start=time.perf_counter();page.goto(BASE,wait_until='networkidle')
        try:reveal_control(page.locator('[data-interface-language]')).wait_for()
        except Exception:
            diagnostic={'records':size,'pageErrors':page_errors,'failedRequests':failed_requests,'consoleErrors':console_errors,'body':page.locator('body').inner_text()[:1000]}
            (OUT/'performance-startup-diagnostic.json').write_text(json.dumps(diagnostic,indent=2),encoding='utf-8');print(json.dumps(diagnostic),flush=True);raise
        startup=(time.perf_counter()-start)*1000
        data=page.evaluate("""async size=>{const db=await import('./src/db.js'),f=await import('./tests/c2_fixture.mjs'),v=await import('./src/backup-validation.js'),h=await import('./src/storage-health.js'),pdf=await import('./src/pdf.js'),w=v.remapBackupWorkspace(f.c2Fixture(),'local-c4-perf-'+size);for(let n=20;n<size;n++)w.clients.push({id:'c4-perf-client-'+n,name:'Synthetic '+n,address:'Synthetic long address '.repeat(8)});await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);let t=performance.now();const loaded=await db.readWorkspace(w.id),loadMs=performance.now()-t;t=performance.now();await db.checkStorageHealth();const healthMs=performance.now()-t;t=performance.now();const integrity=await h.inspectIntegrity([loaded],{publish:false}),integrityMs=performance.now()-t;if(integrity.records!==size||integrity.status!=='clean')throw Error('Incorrect performance fixture');loaded.org.phone='C4 synthetic edit';t=performance.now();await db.writeWorkspace(loaded);const saveMs=performance.now()-t;t=performance.now();const doc=loaded.documents.find(x=>x.id==='invoice-issued'),blob=await pdf.generatePdf(doc,doc.sellerSnapshot,loaded.plan,loaded.settings.locale,loaded.settings);return {records:size,workspaceLoadMs:loadMs,storageHealthMs:healthMs,integrityScanMs:integrityMs,saveCommitMs:saveMs,pdfMs:performance.now()-t,pdfBytes:blob.size,heapBytes:performance.memory?.usedJSHeapSize??null}}""",size)
        page.evaluate("location.hash='#/app/dashboard'");page.wait_for_selector('main#page-content');page.wait_for_function('!!navigator.serviceWorker.controller');context.set_offline(True);start=time.perf_counter();page.reload(wait_until='networkidle');page.wait_for_selector('main#page-content');data.update(coldLandingMs=round(startup,1),offlineWorkspaceRestartMs=round((time.perf_counter()-start)*1000,1));results.append(data);context.close();print('PASS C.4 measured records',size,flush=True)
    browser.close();(OUT/'large-workspaces.json').write_text(json.dumps({'samples':results,'method':'One local unthrottled Chromium sample per size, isolated profiles. Long-text customers plus complete linked financial fixture. No mobile speed guarantee; optional heap is not peak. Worker crypto/restore phases are in the separately rerun C.2 atomic performance evidence.'},indent=2),encoding='utf-8')
