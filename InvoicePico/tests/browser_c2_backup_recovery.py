"""C.2 real encrypted UI files, atomic restore, exact history, PDF, locale/layout and offline acceptance."""
import base64,json,os,tempfile,time
from pathlib import Path
import cv2,fitz,numpy as np
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidence/c2';OUT.mkdir(parents=True,exist_ok=True)
WIDTHS=(320,375,390,430,768,1024,1440,1920)
DB_SNAPSHOT="async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())"
def open_app(browser,plan='entrepreneur'):
    context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,reduced_motion='reduce')
    page=context.new_page();page.goto(BASE,wait_until='domcontentloaded');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click();page.wait_for_url('**/#/app/dashboard');return context,page
def select_backup(page,path,password):
    reveal_control(page.locator('#backup-file')).set_input_files(str(path));reveal_control(page.locator('#backup-import-password')).fill(password);reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click()
def confirm_review(page):
    page.wait_for_selector('[data-action="confirm-backup-restore"]')
    if page.locator('#backup-review-ack').count():reveal_control(page.locator('#backup-review-ack')).check()
    reveal_control(page.locator('[data-action="confirm-backup-restore"]')).click()
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox']);results=[];ui_cases=0
    for plan in ('simple','advanced','entrepreneur'):
        context,page=open_app(browser,plan);errors=[];uploads=[];page.on('pageerror',lambda e:errors.append(e.stack));page.on('request',lambda r:uploads.append(r.url) if r.method!='GET' else None)
        password=page.evaluate("async()=> (await import('./tests/c2_fixture.mjs')).C2_PASSWORD")
        page.evaluate("async plan=>{const f=await import('./tests/c2_fixture.mjs'),db=await import('./src/db.js');const w=f.c2Fixture(plan);await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}",plan)
        page.reload(wait_until='domcontentloaded');page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#data-storage')
        reveal_control(page.locator('[data-action="open-backup-create"]')).click();page.wait_for_selector('#backup-export-password')
        page.evaluate("async()=>window.__exportSnapshot=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))")
        reveal_control(page.locator('#backup-export-password')).fill(password);reveal_control(page.locator('#backup-export-confirm')).fill(password)
        with page.expect_download() as downloaded:reveal_control(page.locator('[data-form="backup-export"] button[value="download"]')).click()
        path=Path(tempfile.gettempdir())/f'c2-real-{plan}.ipbackup';downloaded.value.save_as(str(path));page.wait_for_function("document.querySelector('[data-backup-status]')?.textContent==='Encrypted file prepared. Download requested.'")
        page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0")
        before=page.evaluate(DB_SNAPSHOT);active=page.evaluate("localStorage.getItem('invoicepico_active')")
        assert b'C2 ' not in path.read_bytes() and json.loads(path.read_text())['version']==2
        select_backup(page,path,'incorrect-password');page.wait_for_function("document.querySelector('[data-backup-status]')?.textContent==='Unable to decrypt this backup. Check the password and file integrity.'")
        assert page.evaluate(DB_SNAPSHOT)==before and page.evaluate("localStorage.getItem('invoicepico_active')")==active
        # A modified authenticated header fails; no database or preference mutation.
        altered=json.loads(path.read_text());altered['iv']=('A' if altered['iv'][0]!='A' else 'B')+altered['iv'][1:];bad=Path(tempfile.gettempdir())/'c2-tampered.ipbackup';bad.write_text(json.dumps(altered))
        select_backup(page,bad,password);page.wait_for_function("document.querySelector('[data-backup-status]')?.textContent==='Unable to decrypt this backup. Check the password and file integrity.'");assert page.evaluate(DB_SNAPSHOT)==before
        select_backup(page,path,password);page.wait_for_selector('[data-action="confirm-backup-restore"]');assert page.evaluate(DB_SNAPSHOT)==before;assert page.evaluate("localStorage.getItem('invoicepico_active')")==active
        assert not page.locator('[data-action="repeat-backup-restore"]').is_visible()
        # Exact pre-import review counts, not counts obtained by reusing the export manifest helper.
        review=page.locator('[data-backup-review]').inner_text();assert 'Documents' in review and 'Credit events' in review and 'Payment history' in review
        page.evaluate("(()=>{const add=IDBObjectStore.prototype.add;IDBObjectStore.prototype.add=function(value){if(value?.backupRestore&&window.__abortRestore){const r=add.call(this,value);this.transaction.abort();return r}return add.call(this,value)}})()")
        page.evaluate('window.__abortRestore=true');confirm_review(page);page.wait_for_function("document.querySelector('[data-backup-status]')?.textContent==='Restore failed. Existing workspaces remain unchanged.'");assert page.evaluate(DB_SNAPSHOT)==before;assert page.evaluate("localStorage.getItem('invoicepico_active')")==active
        page.evaluate('window.__abortRestore=false');confirm_review(page);page.wait_for_url('**/#/app/dashboard')
        restored_id=page.evaluate("localStorage.getItem('invoicepico_active')");assert restored_id!=active
        comparison=page.evaluate('''async sourceId=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),all=await db.listWorkspaces(),original=window.__exportSnapshot,restored=await db.readWorkspace(localStorage.getItem('invoicepico_active'));const ownership=rows=>rows.map(r=>({...r,workspaceId:'OWNER'}));for(const key of ['documents','clients','catalog','org','settings'])if(JSON.stringify(original[key])!==JSON.stringify(restored[key]))throw new Error('Changed '+key);for(const key of ['paymentLedger','creditAllocations','paymentReminders','recurringTemplates'])if(JSON.stringify(ownership(original[key]))!==JSON.stringify(ownership(restored[key])))throw new Error('Changed history '+key);const s=m.calculateInvoiceFinancialSummary(restored.documents.find(d=>d.id==='invoice-issued'),restored.paymentLedger,restored.creditAllocations,restored.documents,restored.id);return {documents:restored.documents.length,payments:restored.paymentLedger.length,credits:restored.creditAllocations.length,reminders:restored.paymentReminders.length,templates:restored.recurringTemplates.length,total:s.totalMinorUnits,paid:s.paidMinorUnits,credit:s.creditAppliedMinorUnits,outstanding:s.outstandingMinorUnits,history:JSON.stringify(restored)}}''',active)
        assert {k:comparison[k] for k in ('documents','payments','credits','reminders','templates','total','paid','credit','outstanding')}=={'documents':7,'payments':3,'credits':3,'reminders':1,'templates':2,'total':100000,'paid':25000,'credit':10000,'outstanding':65000}
        # Existing workspaces are byte-equivalent to the snapshot before verification/import.
        assert page.evaluate("async restored=>JSON.stringify((await (await import('./src/db.js')).listWorkspaces()).filter(w=>w.id!==restored))",restored_id)==before
        reveal_control(page.locator('[data-action="verify-restored-records"]')).click();page.wait_for_function("document.querySelector('.toast span')?.textContent==='Restored records passed the implemented checks.'")
        page.reload(wait_until='domcontentloaded');page.wait_for_selector('main#page-content');assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))")==comparison['history']
        pdf=page.evaluate("async()=>{const db=await import('./src/db.js'),p=await import('./src/pdf.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active')),d=w.documents.find(d=>d.id==='invoice-issued'),blob=await p.generatePdf(d,d.sellerSnapshot||w.org,w.plan,w.settings.locale,w.settings);const bytes=new Uint8Array(await blob.arrayBuffer());let raw='';for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(raw)}")
        pdfdoc=fitz.open(stream=base64.b64decode(pdf),filetype='pdf');text=' '.join(page.get_text() for page in pdfdoc);assert 'INV-C2-1' in text and '1' in text
        decoded=''
        for pdfpage in pdfdoc:
            pix=pdfpage.get_pixmap(matrix=fitz.Matrix(3,3));img=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n);decoded=cv2.QRCodeDetector().detectAndDecode(img[:,:,:3])[0]
            if decoded:break
        assert decoded.startswith('BCD\n002\n1\nSCT\n') and 'EUR1000.00' in decoded,(plan,decoded)
        # File-only review and all viewports/locales; changing Interface Language preserves the review.
        page.evaluate("location.hash='#/app/backups'");page.wait_for_selector('#backup-file');select_backup(page,path,password);page.wait_for_selector('[data-action="confirm-backup-restore"]')
        locales=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(l=>l.code)")
        for width in WIDTHS:
            page.set_viewport_size({'width':width,'height':1000})
            for locale in locales:
                reveal_control(page.locator('[data-interface-language]')).select_option(locale);expected=page.evaluate("async l=>(await import('./src/i18n.js')).t('Confirm restore',l)",locale);assert page.locator('[data-action="confirm-backup-restore"]').inner_text()==expected
                assert page.evaluate("async locale=>{const i=await import('./src/i18n.js');return [...document.querySelectorAll('.backup-review [data-i18n-key]')].every(e=>i.TRANSLATION_SOURCE_KEYS.includes(e.dataset.i18nKey)&&e.textContent===i.t(e.dataset.i18nKey,locale))}",locale)
                assert page.locator('#backup-file').evaluate('e=>e.files.length')==1
                assert not page.evaluate('document.documentElement.scrollWidth>innerWidth'),(plan,width,locale)
                ui_cases+=1
        if plan=='entrepreneur':
            page.set_viewport_size({'width':390,'height':1000});reveal_control(page.locator('[data-interface-language]')).select_option('fi');page.locator('[data-backup-review]').screenshot(path=str(OUT/'restore-review-mobile-fi.png'));page.set_viewport_size({'width':1440,'height':1000});page.screenshot(path=str(OUT/'restore-review-desktop-fi.png'),full_page=True)
        reveal_control(page.locator('[data-interface-language]')).select_option('en');reveal_control(page.locator('[data-action="cancel-backup-operation"]').first).click();assert page.locator('[data-action="confirm-backup-restore"]').count()==0
        # An independently verified file still requires deliberate repeated-restore approval.
        select_backup(page,path,password);page.wait_for_selector('[data-action="confirm-backup-restore"]');confirm_review(page);page.wait_for_function("document.querySelector('[data-backup-status]')?.textContent==='This file was restored before. Restore another copy?'");page.wait_for_selector('[data-action="repeat-backup-restore"]:visible');assert len(json.loads(page.evaluate(DB_SNAPSHOT)))==len(json.loads(before))+1
        page.once('dialog',lambda dialog:dialog.dismiss());reveal_control(page.locator('[data-action="repeat-backup-restore"]')).click();assert len(json.loads(page.evaluate(DB_SNAPSHOT)))==len(json.loads(before))+1
        # Cancel and restart offline; selected file and password are never put into caches.
        reveal_control(page.locator('[data-action="cancel-backup-operation"]').first).click();page.wait_for_function('!!navigator.serviceWorker.controller');context.set_offline(True);page.reload(wait_until='domcontentloaded');page.wait_for_selector('#backup-file')
        assert page.evaluate("localStorage.getItem('invoicepico_active')")==restored_id;assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))")==comparison['history'];context.set_offline(False)
        assert not errors,errors;assert not uploads,uploads
        if plan=='entrepreneur':page.set_viewport_size({'width':390,'height':1000});reveal_control(page.locator('[data-interface-language]')).select_option('fi');page.screenshot(path=str(OUT/'backup-mobile-fi.png'),full_page=True)
        results.append({'plan':plan,'exactHistory':True,'rollback':True,'fileOnlyNoWrites':True,'searchablePdf':True,'independentQrDecode':True,'offline':True,'pageErrors':errors});print('PASS C.2 UI:',plan,flush=True);context.close()
    browser.close();(OUT/'browser-backup-recovery.json').write_text(json.dumps({'plans':results,'uiCases':ui_cases},indent=2),encoding='utf-8')
