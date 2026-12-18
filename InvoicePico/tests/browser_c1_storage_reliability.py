"""C.1 isolated real IndexedDB, failure injection, two tabs and offline acceptance."""
import json, os, time
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
PROJECT=Path(__file__).resolve().parents[1]
WIDTHS=(320,375,390,430,768,1024,1440,1920)
LOCALES=('en','fi','et','sv','nb','da','de','es','tr','fr','it','nl','pl','pt-PT','pt-BR','uk','cs','sk','hu','ro','el','lt','lv')
INJECT='''()=>{const native=IDBObjectStore.prototype.put;IDBObjectStore.prototype.put=function(...args){if(window.__storageFailure==='quota')throw new DOMException('Injected quota failure','QuotaExceededError');if(window.__storageFailure==='abort'){const request=native.apply(this,args);this.transaction.abort();return request}return native.apply(this,args)}}'''
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce')
    page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until='domcontentloaded');reveal_control(page.locator('[data-interface-language]').first).select_option('en');page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate(INJECT)
    page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#data-storage');reveal_control(page.locator('[data-action="check-storage-health"]')).click();page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().readable===true")
    assert page.evaluate("async()=>(await import('./src/storage-health.js')).storageHealth().writable")
    persistence_before=page.evaluate("async()=>(await import('./src/storage-health.js')).storageHealth().persistence")
    if page.locator('[data-action="request-storage-persistence"]').count():reveal_control(page.locator('[data-action="request-storage-persistence"]')).click()
    persistence_after=page.evaluate("async()=>(await import('./src/storage-health.js')).storageHealth().persistence")
    assert persistence_after in ('granted','denied','not-granted','unsupported','unknown')
    reveal_control(page.locator('[data-action="check-storage-integrity"]')).click();page.wait_for_function("async()=>!!(await import('./src/storage-health.js')).storageHealth().integrity")
    page.evaluate("()=>{window.__getAll=IDBObjectStore.prototype.getAll;IDBObjectStore.prototype.getAll=function(){throw new DOMException('Synthetic inspection failure','SecurityError')}}")
    reveal_control(page.locator('[data-action="check-storage-integrity"]')).click();page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().integrity?.status==='unavailable'")
    assert 'Inspection unavailable' in page.locator('#data-storage').inner_text()
    page.evaluate("IDBObjectStore.prototype.getAll=window.__getAll;delete window.__getAll")
    reveal_control(page.locator('[data-action="check-storage-integrity"]')).click();page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().integrity?.status==='clean'")
    # Non-navigation actions must preserve an explicitly unsaved Settings form.
    company=page.locator('#settings-form [name="name"]');reveal_control(company).fill('C1 unsaved Settings')
    escape_messages=[]
    def escape_dialog(dialog):
        escape_messages.append(dialog.message);dialog.accept()
    page.on('dialog',escape_dialog);page.keyboard.press('Escape');page.remove_listener('dialog',escape_dialog)
    assert not escape_messages,'Escape without a modal must not discard a dirty Settings form'
    reveal_control(page.locator('[data-action="toggle-theme"]')).click();page.wait_for_selector('.app-shell[data-theme="dark"]')
    assert company.input_value()=='C1 unsaved Settings'
    reveal_control(page.locator('[data-action="remove-company-logo"]')).click();page.wait_for_timeout(200)
    assert company.input_value()=='C1 unsaved Settings'
    page.once('dialog',lambda dialog:dialog.dismiss());page.evaluate("location.hash='#/app/documents'");page.wait_for_timeout(100)
    assert page.evaluate('location.hash')=='#/app/settings'
    assert company.input_value()=='C1 unsaved Settings'
    page.once('dialog',lambda dialog:dialog.accept())
    # Browser save failure: current UI input stays present and committed state is unchanged.
    page.evaluate("location.hash='#/app/documents'");page.wait_for_selector('[data-action="new-doc"]');reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('.editor-form')
    doc_id=page.evaluate("location.hash.split('/').pop()")
    page.wait_for_timeout(600)
    read_description="async id=>{const db=await import('./src/db.js');const ws=await db.readWorkspace(localStorage.getItem('invoicepico_active'));return ws.documents.find(d=>d.id===id).lines[0].description}"
    old=page.evaluate(read_description,doc_id)
    page.evaluate("window.__storageFailure='quota'");control=page.locator('[data-line="0"][data-lfield="description"]');reveal_control(control).fill('Retained Finnish ääkköset after failed save');page.wait_for_timeout(750)
    assert control.input_value()=='Retained Finnish ääkköset after failed save'
    assert page.evaluate(read_description,doc_id)==old
    assert page.locator('[data-storage-failure]').is_visible()
    assert page.evaluate("async()=>['failed','unavailable'].includes((await import('./src/storage-health.js')).storageHealth().saveState)")
    reveal_control(page.locator('#document-language')).select_option('fi')
    page.wait_for_function("document.querySelector('.toast span')?.textContent==='Keep this page open and retry saving.'")
    assert page.locator('#document-language').input_value()=='fi'
    assert page.locator('[data-interface-language]').input_value()=='en'
    page.evaluate("window.__storageFailure=null");reveal_control(page.locator('[data-action="retry-local-save"]')).click();page.wait_for_function("async()=> (await import('./src/storage-health.js')).storageHealth().saveState==='saved'")
    assert page.evaluate(read_description,doc_id)=='Retained Finnish ääkköset after failed save'
    # Failed invoice issuance must not look issued; financial database status remains draft.
    page.evaluate("window.__storageFailure='abort'");reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent');page.wait_for_timeout(700)
    status=page.evaluate("async id=>{const db=await import('./src/db.js');return (await db.readWorkspace(localStorage.getItem('invoicepico_active'))).documents.find(d=>d.id===id).status}",doc_id)
    assert status=='draft'
    assert page.locator('[data-doc-field="status"]').input_value()=='draft'
    page.evaluate("window.__storageFailure=null");reveal_control(page.locator('[data-action="retry-local-save"]')).click();page.wait_for_timeout(550)
    # Explicit-save forms retain their DOM draft on navigation cancellation and failed submit.
    page.evaluate("location.hash='#/app/clients'");page.wait_for_selector('[data-action="open-client"]');reveal_control(page.locator('[data-action="open-client"]').first).click();customer=page.locator('[data-form="client"]');reveal_control(customer.locator('[name="name"]')).fill('C1 retained customer')
    page.once('dialog',lambda dialog:dialog.dismiss());page.evaluate("location.hash='#/app/catalog'");page.wait_for_timeout(120)
    assert page.evaluate('location.hash')=='#/app/clients'
    assert customer.locator('[name="name"]').input_value()=='C1 retained customer'
    page.evaluate("window.__storageFailure='quota'");reveal_control(customer.locator('button[type="submit"]')).click();page.wait_for_timeout(300)
    assert customer.is_visible() and customer.locator('[name="name"]').input_value()=='C1 retained customer'
    page.evaluate("window.__storageFailure=null");reveal_control(customer.locator('button[type="submit"]')).click();page.wait_for_timeout(350)
    assert not page.locator('[data-form="client"]').count()
    assert page.evaluate("async()=>{const w=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'));return w.clients.filter(c=>c.name==='C1 retained customer').length}")==1
    print('PASS UI: real IndexedDB probe, actual persistence result',persistence_before,'->',persistence_after,'quota/abort retention and retry',flush=True)

    # Actual IndexedDB consistency, isolated from the app workspace and from any user profile.
    result=page.evaluate('''async()=>{
      const db=await import('./src/db.js'),model=await import('./src/model.js'),health=await import('./src/storage-health.js'),rec=await import('./src/recurring-invoices.js');
      const ws=model.createWorkspace('C1 isolated integrity fixture','entrepreneur');ws.clients=[{id:'client',name:'Test customer'}];
      const inv=model.makeDocument(ws,'invoice');Object.assign(inv,{status:'sent',issueDate:'2026-12-01',dueDate:'2026-12-02',clientId:'client',client:ws.clients[0],lines:[{id:'line',description:'Service',quantity:1,price:100,taxRate:0,discount:0}],currency:'EUR'});ws.documents=[inv];
      const quote=model.makeDocument(ws,'quote');Object.assign(quote,{status:'accepted',validUntil:'2027-12-31',client:ws.clients[0],lines:structuredClone(inv.lines),currency:'EUR'});ws.documents.push(quote);
      const template=rec.createRecurringTemplate(ws,{name:'Monthly',sourceDocument:inv,frequency:'monthly',startDate:'2026-12-01',dueDays:14});template.revision=1;ws.recurringTemplates=[template];await db.writeWorkspace(ws);
      const snapshot=JSON.stringify(await db.readWorkspace(ws.id)),failures=[];
      const operations=[['payment',()=>db.recordInvoicePayment(ws.id,inv.id,{id:'payment',operationId:'payment-op',amountMinorUnits:1000,currency:'EUR',paymentDate:'2026-12-03',method:'bankTransfer'})],['reminder',()=>db.savePaymentReminder(ws.id,inv.id,{id:'reminder',operationId:'reminder-op',expectedOutstandingMinorUnits:10000,reminderDate:'2026-12-15',documentLanguage:'en'})],['recurring',()=>db.generateRecurringInvoice(ws.id,template.id,'2026-12-01',1)],['conversion',()=>db.convertQuoteToInvoice(ws.id,quote.id)],['credit',()=>db.createInvoiceCreditNote(ws.id,inv.id,[{sourceLineId:'line',quantity:.1}],'Correction','credit-op')]];
      for(const [name,operation] of operations){window.__storageFailure='abort';let rejected=false;try{await operation()}catch{rejected=true}window.__storageFailure=null;if(!rejected)throw new Error('Failure injection did not reject '+name);if(JSON.stringify(await db.readWorkspace(ws.id))!==snapshot)throw new Error('Partial write: '+name);failures.push(name)}
      const paid=await db.recordInvoicePayment(ws.id,inv.id,{id:'payment',operationId:'payment-op',amountMinorUnits:1000,currency:'EUR',paymentDate:'2026-12-03',method:'bankTransfer'});const duplicate=await db.recordInvoicePayment(ws.id,inv.id,{id:'payment',operationId:'payment-op',amountMinorUnits:1000,currency:'EUR',paymentDate:'2026-12-03',method:'bankTransfer'});if(duplicate.workspace.paymentLedger.length!==1)throw new Error('Retry duplicated payment');
      const credit=await db.createInvoiceCreditNote(ws.id,inv.id,[{sourceLineId:'line',quantity:.1}],'Correction','credit-op');await db.issueInvoiceCreditNote(ws.id,credit.creditNote.id);const beforeCredit=JSON.stringify(await db.readWorkspace(ws.id));window.__storageFailure='quota';try{await db.applyCreditToInvoice(ws.id,credit.creditNote.id,{operationId:'apply-op',amountMinorUnits:1000,currency:'EUR',allocationDate:'2026-12-03'})}catch{}window.__storageFailure=null;if(JSON.stringify(await db.readWorkspace(ws.id))!==beforeCredit)throw new Error('Phantom credit allocation');
      await db.applyCreditToInvoice(ws.id,credit.creditNote.id,{operationId:'apply-op',amountMinorUnits:1000,currency:'EUR',allocationDate:'2026-12-03'});
      await db.savePaymentReminder(ws.id,inv.id,{id:'reminder',operationId:'reminder-op',expectedOutstandingMinorUnits:8000,reminderDate:'2026-12-15',documentLanguage:'en'});await db.generateRecurringInvoice(ws.id,template.id,'2026-12-01',1);await db.convertQuoteToInvoice(ws.id,quote.id);
      const completed=await db.readWorkspace(ws.id);const integrity=await health.inspectIntegrity([completed]);if(integrity.status!=='clean')throw new Error(JSON.stringify(integrity.issues));
      const backup=await import('./src/backup.js'),restored=model.sanitizeImportedWorkspace(await backup.decryptBackup(await backup.encryptBackup(completed,'C1-test-passphrase-only'),'C1-test-passphrase-only'));if((await health.inspectIntegrity([restored])).status!=='clean')throw new Error('Backup integrity');await db.writeWorkspace(restored);
      return {id:ws.id,invoiceId:inv.id,failedOperations:failures,backupRecords:restored.documents.length,integrity:integrity.status};
    }''')
    print('PASS financial failure injection and encrypted backup:',result,flush=True)
    # Two independent JS module contexts share only the real IndexedDB database.
    tab=context.new_page();tab.goto(BASE,wait_until='networkidle');tab.wait_for_selector('[data-interface-language]');tab.wait_for_timeout(500)
    for candidate in (page,tab):candidate.evaluate("async id=>{const d=await import('./src/db.js');window.__stale=await d.readWorkspace(id)}",result['id'])
    page.evaluate("async id=>{const db=await import('./src/db.js');window.__stale.documents.find(d=>d.id===id).notes='Tab A committed';await db.writeWorkspace(window.__stale)}",result['invoiceId'])
    conflict=tab.evaluate("async id=>{const db=await import('./src/db.js');window.__stale.documents.find(d=>d.id===id).notes='Tab B stale';try{await db.writeWorkspace(window.__stale);return false}catch(e){return e.code==='storage-conflict'}}",result['invoiceId'])
    assert conflict
    assert page.evaluate("async ids=>(await (await import('./src/db.js')).readWorkspace(ids.id)).documents.find(d=>d.id===ids.invoiceId).notes",result)=='Tab A committed'
    # Stale unrelated metadata must merge current payment history and changed documents.
    tab.evaluate("async()=>{const db=await import('./src/db.js');window.__stale.documents.find(d=>d.notes==='Tab B stale').notes='';window.__stale.name='Metadata edit';await db.writeWorkspace(window.__stale)}")
    assert page.evaluate("async id=>{const w=await (await import('./src/db.js')).readWorkspace(id);return w.name==='Metadata edit'&&w.paymentLedger.length===1&&w.documents.some(d=>d.notes==='Tab A committed')}",result['id'])
    print('PASS two-tab conflict rejection and independent metadata/financial-history merge',flush=True)
    page.evaluate('''async()=>{const db=await import('./src/db.js'),model=await import('./src/model.js'),workspace=model.createWorkspace('C1 deleted workspace guard','simple');await db.writeWorkspace(workspace);const stale=await db.readWorkspace(workspace.id);await db.deleteWorkspace(workspace.id);let rejected=false;try{await db.writeWorkspace(stale)}catch(error){rejected=error.code==='storage-conflict'}if(!rejected||await db.readWorkspace(workspace.id))throw new Error('A stale save recreated a deleted workspace')}''')
    print('PASS deleted workspace cannot be recreated by a stale save',flush=True)
    # Layout and all 23 catalogs through the real Settings view, for all plans.
    page.on('dialog',lambda dialog:dialog.accept())
    cases=0
    for plan in ('simple','advanced','entrepreneur'):
        page.evaluate("location.hash='#/signin'");page.wait_for_timeout(90);reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#data-storage')
        for width in WIDTHS:
            page.set_viewport_size({'width':width,'height':950})
            for locale in LOCALES:
                reveal_control(page.locator('[data-interface-language]').first).select_option(locale)
                assert page.locator('#data-storage').is_visible()
                assert page.locator('#data-storage h2').inner_text()==page.evaluate("async code=>(await import('./src/i18n.js')).t('Data & Storage',code)",locale)
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),(plan,width,locale)
                cases+=1
    print('PASS Data & Storage responsive/locale UI:',cases,'cases',flush=True)
    state_cases=page.evaluate('''async locales=>{const h=await import('./src/storage-health.js'),i=await import('./src/i18n.js');let cases=0;for(const locale of locales){for(const [state,error] of [['unsaved',null],['failed',new DOMException('Injected','QuotaExceededError')],['conflict',Object.assign(new Error('Injected'),{code:'storage-conflict'})],['unavailable',new DOMException('Injected','InvalidStateError')]]){document.querySelector('[data-interface-language]').value=locale;document.querySelector('[data-interface-language]').dispatchEvent(new Event('change',{bubbles:true}));if(error)h.storageFailure(error);else{h.markStorageClean();h.markStorageDirty()}const expected=i.t({unsaved:'Unsaved changes',failed:'Save failed',conflict:'Conflicting changes',unavailable:'Unavailable'}[state],locale);if(![...document.querySelectorAll('[data-save-state]')].some(node=>node.textContent===expected))throw new Error('Untranslated state '+state+' '+locale);cases++}}h.markStorageClean();return cases}''',list(LOCALES))
    print('PASS localized unsaved/failure/conflict/unavailable states:',state_cases,flush=True)
    reveal_control(page.locator('[data-interface-language]').first).select_option('fi');page.set_viewport_size({'width':390,'height':1000});page.locator('#data-storage').screenshot(path=str(Path(os.environ.get('TEMP','.'))/'invoicepico-c1-storage-mobile.png'))
    performance_results=page.evaluate('''async()=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),h=await import('./src/storage-health.js'),output=[];for(const count of [25,1000,10000]){const workspace=m.createWorkspace('C1 synthetic benchmark','simple'),source=m.makeDocument(workspace,'invoice');workspace.documents=Array.from({length:count},(_,index)=>({...structuredClone(source),id:'benchmark-'+index,number:'BENCH-'+index}));await db.writeWorkspace(workspace);let started=performance.now();await db.checkStorageHealth();const healthMs=performance.now()-started;started=performance.now();const result=await h.inspectIntegrity([workspace]);output.push({records:result.records,healthMs:Math.round(healthMs),integrityMs:Math.round(performance.now()-started),status:result.status});await db.deleteWorkspace(workspace.id)}return output}''')
    assert all(item['status']=='clean' for item in performance_results),performance_results
    print('PASS small/medium/large synthetic diagnostics:',performance_results,flush=True)
    # Reopen the current app offline without altering any origin storage.
    reveal_control(page.locator('[data-interface-language]').first).select_option('en');page.wait_for_function('!!navigator.serviceWorker.controller');page.evaluate("location.hash='#/app/settings'");page.wait_for_timeout(500);context.set_offline(True);page.reload(wait_until='domcontentloaded');page.wait_for_selector('#data-storage');reveal_control(page.locator('[data-action="check-storage-health"]')).click();page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().readable===true");context.set_offline(False)
    assert not errors,errors
    # Database lifecycle in a separate context/database: versionchange closes an idle connection.
    lifecycle=tab.evaluate('''async()=>{const d=await import('./src/db.js');await d.openDB();return await new Promise((resolve,reject)=>{const r=indexedDB.open('invoicepico-local-v1',2);r.onupgradeneeded=()=>{};r.onblocked=()=>reject(new Error('Application connection did not close on versionchange'));r.onerror=()=>reject(r.error);r.onsuccess=()=>{r.result.close();resolve(true)}})}''')
    assert lifecycle
    # Existing app intentionally remains blocked until its newer compatible version is loaded.
    version=page.evaluate("async()=>{try{await (await import('./src/db.js')).openDB();return false}catch(e){return e.name==='VersionError'}}")
    assert version
    print('PASS offline Settings/IndexedDB, database versionchange closure and VersionError reporting',flush=True)
    # Real blocked upgrade and closed-connection retry in their own browser origin profile.
    isolated=browser.new_context();isolated.route('**/c1-lifecycle.html',lambda route:route.fulfill(content_type='text/html',body='<html><body>C.1 isolated lifecycle harness</body></html>'));life=isolated.new_page();life.goto(BASE+'c1-lifecycle.html')
    lifecycle_results=life.evaluate('''async()=>{
      const db=await import('./src/db.js'),h=await import('./src/storage-health.js');let connection=await db.openDB();connection.close();let closed=false;try{await db.listWorkspaces()}catch(error){closed=error.name==='InvalidStateError'}await db.listWorkspaces();
      connection=await db.openDB();connection.close();try{await db.listWorkspaces()}catch{}
      const native=IDBFactory.prototype.open;const foreign=await new Promise((resolve,reject)=>{const r=native.call(indexedDB,'invoicepico-local-v1',1);r.onsuccess=()=>resolve(r.result);r.onerror=()=>reject(r.error)});foreign.onversionchange=()=>{};
      IDBFactory.prototype.open=function(name,version){return native.call(this,name,name==='invoicepico-local-v1'?2:version)};
      let blocked=false;try{await db.openDB()}catch(error){blocked=error.name==='VersionError'&&h.storageHealth().connection==='blocked'}foreign.close();IDBFactory.prototype.open=native;await new Promise(resolve=>setTimeout(resolve,80));return {closedConnectionDetected:closed,reopened:true,blockedGuidance:blocked};
    }''')
    assert all(lifecycle_results.values()),lifecycle_results
    isolated.close();print('PASS blocked-upgrade and closed-connection retry:',lifecycle_results,flush=True)
    report={'uiCases':cases,'localizedStateCases':state_cases,'performance':performance_results,'persistenceBefore':persistence_before,'persistenceAfter':persistence_after,'financialFailureInjection':result,'twoTabConflict':True,'offline':True,'versionchange':True,'lifecycle':lifecycle_results,'pageErrors':errors}
    out=PROJECT/'docs'/'evidence'/'c1';out.mkdir(parents=True,exist_ok=True);(out/'browser-acceptance.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    context.close();browser.close()
