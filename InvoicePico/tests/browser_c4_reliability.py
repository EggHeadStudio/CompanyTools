"""True separate-tab transaction contention, interruptions, pending edits and worker cancellation."""
import json,os,time
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c4';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
LOCK="""()=>new Promise(resolve=>{const r=indexedDB.open('invoicepico-local-v1',1);r.onsuccess=()=>{const db=r.result,tx=db.transaction('workspaces','readwrite'),store=tx.objectStore('workspaces');window.__release=false;const keep=()=>{const request=store.get('__c4_read_lock__');request.onsuccess=()=>{if(!window.__release)keep()}};keep();tx.oncomplete=()=>db.close();resolve(true)}})"""
def seed(page):return page.evaluate("async()=>{const d=await import('./src/db.js'),f=await import('./tests/c4_scenario.mjs');return (await f.createC4Scenario(d)).workspace}")
def launch(page,workspace_id,expression):
    page.evaluate("async id=>{window.__c4Db=await import('./src/db.js');await window.__c4Db.readWorkspace(id)}",workspace_id)
    page.evaluate("args=>{window.__raceResult=null;("+expression+")(window.__c4Db,args).then(result=>window.__raceResult={status:'fulfilled',invoiceId:result.invoice?.id,idempotent:result.idempotent},error=>window.__raceResult={status:'rejected',code:error.code||error.name})}",workspace_id)
def result(page):page.wait_for_function('window.__raceResult!==null');return page.evaluate('window.__raceResult')
def read(page,wid):return page.evaluate("async id=>await (await import('./src/db.js')).readWorkspace(id)",wid)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True);context=browser.new_context(reduced_motion='reduce');a=context.new_page();b=context.new_page();lock=context.new_page()
    for page in [a,b,lock]:page.goto(BASE);page.wait_for_selector('[data-interface-language]')
    races=[]
    for name in ['payment-payment','payment-credit','allocation-reversal','reminder-payment','recurring-recurring','quote-quote']:
        w=seed(a);wid=w['id'];credit=w['documents'][0]['id'];rev=w['recurringTemplates'][0]['revision']
        if name=='payment-credit':
            credit=a.evaluate("async id=>{const db=await import('./src/db.js');const c=await db.createInvoiceCreditNote(id,'c4-invoice',[{sourceLineId:'c4-line',quantity:.5}],'C4 competing credit','c4-competing-credit');await db.issueInvoiceCreditNote(id,c.creditNote.id);return c.creditNote.id}",wid)
        if name=='quote-quote':
            a.evaluate("async id=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),w=await db.readWorkspace(id),q=m.makeDocument(w,'quote');Object.assign(q,{id:'c4-race-quote',number:'QTE-C4-RACE',issueDate:'2026-12-01',validUntil:'2027-12-31',clientId:w.clients[0].id,client:w.clients[0]});q.lines[0].description='C4 valid race quotation';q.lines[0].price=10;m.transitionQuoteStatus(q,'sent');m.transitionQuoteStatus(q,'accepted');w.documents.push(q);await db.writeWorkspace(w)}",wid)
        payment="(db,id)=>db.recordInvoicePayment(id,'c4-invoice',{operationId:'c4-race-payment',amountMinorUnits:40000,currency:'EUR',paymentDate:'2026-12-16',method:'bankTransfer'})"
        if name=='payment-payment':expressions=[payment,payment.replace('c4-race-payment','c4-race-payment-other')]
        elif name=='payment-credit':expressions=[payment.replace('40000','50000'),f"(db,id)=>db.applyCreditToInvoice(id,{json.dumps(credit)},{{operationId:'c4-race-allocation',amountMinorUnits:50000,currency:'EUR',allocationDate:'2026-12-16'}})"]
        elif name=='allocation-reversal':
            note=next(d for d in w['documents'] if d['kind']=='credit')['id'];allocation=next(e for e in w['creditAllocations'] if e['operationId']=='c4-credit-current')['id']
            expressions=[f"(db,id)=>db.reverseCreditAllocation(id,{json.dumps(note)},{json.dumps(allocation)},'C4 race reversal','c4-race-reversal')",f"(db,id)=>db.applyCreditToInvoice(id,{json.dumps(note)},{{operationId:'c4-race-reapply',amountMinorUnits:10000,currency:'EUR',allocationDate:'2026-12-16'}})"]
        elif name=='reminder-payment':expressions=["(db,id)=>db.savePaymentReminder(id,'c4-invoice',{id:'c4-race-reminder',operationId:'c4-race-reminder-op',expectedOutstandingMinorUnits:60000,reminderDate:'2026-12-16',documentLanguage:'fi'})",payment.replace('40000','10000')]
        elif name=='recurring-recurring':expressions=[f"(db,id)=>db.generateRecurringInvoice(id,'c4-template','2027-01-01',{rev})"]*2
        else:expressions=["(db,id)=>db.convertQuoteToInvoice(id,'c4-race-quote')"]*2
        # Both module contexts are warm before locking; neither operation can commit early.
        for page in [a,b]:page.evaluate("async id=>{window.__c4Db=await import('./src/db.js');await window.__c4Db.readWorkspace(id)}",wid)
        lock.evaluate(LOCK)
        # Start without another warm-up read, which would itself wait behind the lock.
        for page,expression in zip([a,b],expressions):page.evaluate("id=>{window.__raceResult=null;("+expression+")(window.__c4Db,id).then(r=>window.__raceResult={status:'fulfilled',invoiceId:r.invoice?.id,idempotent:r.idempotent},e=>window.__raceResult={status:'rejected',code:e.code||e.name,message:e.message})}",wid)
        assert a.evaluate('window.__raceResult') is None and b.evaluate('window.__raceResult') is None
        lock.evaluate('window.__release=true');outcomes=[result(a),result(b)];stored=read(a,wid)
        state=a.evaluate("async id=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),h=await import('./src/storage-health.js'),w=await db.readWorkspace(id),s=m.calculateInvoiceFinancialSummary(w.documents.find(x=>x.id==='c4-invoice'),w.paymentLedger,w.creditAllocations,w.documents,w.id);return {outstanding:s.outstandingMinorUnits,integrity:s.integrityError,diagnostics:(await h.inspectIntegrity([w],{publish:false})).status}}",wid)
        assert state['outstanding']>=0 and not state['integrity'] and state['diagnostics']=='clean',(name,state,outcomes)
        if name in ['payment-payment','payment-credit']:assert sum(x['status']=='fulfilled' for x in outcomes)==1,(name,outcomes)
        if name=='recurring-recurring':assert sum(x['periodDate']=='2027-01-01' for x in stored['recurringTemplates'][0]['generatedPeriods'])==1
        if name=='quote-quote':assert len([x for x in stored['documents'] if x.get('sourceQuoteId')=='c4-race-quote'])==1,outcomes
        if name=='reminder-payment':
            assert next(x for x in stored['paymentReminders'] if x['id']=='c4-reminder')['outstandingMinorUnits']==65000
            created=[x for x in stored['paymentReminders'] if x['id']=='c4-race-reminder']
            if outcomes[0]['status']=='fulfilled':assert len(created)==1 and created[0]['outstandingMinorUnits']==60000
            else:assert not created
            assert len([x for x in stored['paymentLedger'] if x['operationId']=='c4-race-payment'])==1
            assert state['outstanding']==50000
        races.append({'scenario':name,'actualSeparateTabs':True,'bothPendingBehindTransaction':True,'outcomes':outcomes,'state':state});print('PASS C.4 contention',name,flush=True)
    # Close a tab with a queued financial operation; retry inspects the real committed ledger.
    w=seed(a);wid=w['id'];lock.evaluate(LOCK);a.evaluate("async id=>{const d=await import('./src/db.js');window.__closing=d.recordInvoicePayment(id,'c4-invoice',{operationId:'c4-closed-ambiguous',amountMinorUnits:1000,currency:'EUR',paymentDate:'2026-12-16',method:'bankTransfer'}).catch(()=>{})}",wid);a.close(run_before_unload=False);lock.evaluate('window.__release=true')
    retry=b.evaluate("async id=>{const d=await import('./src/db.js');await d.recordInvoicePayment(id,'c4-invoice',{operationId:'c4-closed-ambiguous',amountMinorUnits:1000,currency:'EUR',paymentDate:'2026-12-16',method:'bankTransfer'});const w=await d.readWorkspace(id);return w.paymentLedger.filter(x=>x.operationId==='c4-closed-ambiguous').length}",wid);assert retry==1
    # Real worker cancellation must never download, import or write records.
    cancellation=b.evaluate("""async()=>{const d=await import('./src/db.js'),f=await import('./tests/c2_fixture.mjs'),j=await import('./src/backup-jobs.js'),before=JSON.stringify(await d.listWorkspaces()),w=f.c2Fixture();w.documents[0].notes='C4 long synthetic text '.repeat(4000);const job=j.startBackupJob({kind:'encrypt',workspace:w,password:'C4 synthetic cancellation only'});setTimeout(()=>job.cancel(),20);let code;try{await job.promise;code='unexpected-success'}catch(e){code=e.code}return {code,unchanged:JSON.stringify(await d.listWorkspaces())===before}}""");assert cancellation=={'code':'backup-cancelled','unchanged':True}
    context.close();context=browser.new_context(reduced_motion='reduce');b=context.new_page();lock=context.new_page()
    for page in [b,lock]:page.goto(BASE);page.wait_for_selector('[data-interface-language]')
    # Edits arriving while a real write is blocked must be saved after that write, never overwritten by it.
    b.evaluate("location.hash='#/signin'");reveal_control(b.locator('[data-interface-language]')).select_option('en');reveal_control(b.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();b.wait_for_url('**/#/app/dashboard');b.evaluate("location.hash='#/app/documents'");reveal_control(b.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();b.wait_for_selector('.editor-form');b.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().saveState==='saved'")
    docid=b.url.split('/').pop();b.wait_for_function("async id=>{const d=await import('./src/db.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active'));return w?.documents.some(x=>x.id===id)}",arg=docid);b.wait_for_timeout(600);control=b.locator('[data-line="0"][data-lfield="description"]');b.evaluate("async()=>{window.__events=[];const h=await import('./src/storage-health.js');window.__c4Health=h;h.subscribeStorageHealth(s=>window.__events.push({state:s.saveState,dirty:s.dirty,pending:s.pendingWrites,value:document.querySelector('[data-lfield=description]')?.value}));const put=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(v){window.__events.push({write:v.documents?.[0]?.lines?.[0]?.description});return put.call(this,v)}}");lock.evaluate(LOCK);reveal_control(control).fill('C4 first queued edit');b.wait_for_function("window.__c4Health.storageHealth().pendingWrites>0");reveal_control(control).fill('C4 second edit during write');assert b.evaluate("async()=>(await import('./src/storage-health.js')).storageHealth().saveState")!='saved';lock.evaluate('window.__release=true');b.wait_for_function("window.__c4Health.storageHealth().saveState==='saved'")
    actual=b.evaluate("async id=>{const d=await import('./src/db.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active'));return w.documents.find(x=>x.id===id).lines[0].description}",docid);
    if actual!='C4 second edit during write':
        first={'actual':actual,'events':b.evaluate('window.__events'),'input':control.input_value(),'health':b.evaluate("async()=>(await import('./src/storage-health.js')).storageHealth()")};b.wait_for_timeout(800);first['later']=b.evaluate("async id=>{const d=await import('./src/db.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active'));return w.documents.find(x=>x.id===id).lines[0].description}",docid);print(json.dumps(first),flush=True);raise AssertionError('New edit not committed when saved was shown')
    reveal_control(control).fill('C4 interrupted edit');b.once('dialog',lambda dialog:dialog.accept());b.reload(wait_until='domcontentloaded');b.wait_for_selector('.editor-form');after_reload=b.locator('[data-line="0"][data-lfield="description"]').input_value();assert after_reload in ('C4 second edit during write','C4 interrupted edit')
    interruptions={'newEditDuringPendingWrite':True,'savedOnlyAfterCommit':True,'reloadCommittedDataIntact':True,'uncommittedEditSurvived':after_reload=='C4 interrupted edit'}
    context.close();browser.close();(OUT/'reliability-races.json').write_text(json.dumps({'races':races,'tabCloseRetryOneEvent':retry==1,'workerCancellation':cancellation,'interruptions':interruptions,'personalProfileUsed':False},indent=2),encoding='utf-8')
