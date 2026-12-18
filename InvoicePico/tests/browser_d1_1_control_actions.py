"""Exercise previously uncovered native controls and actual results in a disposable profile."""
import json, os, tempfile
from pathlib import Path
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')))
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
READ="async()=>await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
results=[]
with sync_playwright() as p, tempfile.TemporaryDirectory(prefix='d11-controls-') as tmp:
 browser=p.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',permissions=['clipboard-read','clipboard-write'],accept_downloads=True);page=context.new_page();dialogs=[];responses=[];errors=[];page.on('dialog',lambda d:(dialogs.append(d.message),d.dismiss() if responses and responses.pop(0)=='dismiss' else d.accept()));page.on('pageerror',lambda e:errors.append(str(e)));page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),d=await import('./src/db.js'),w=f.c2Fixture();await d.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}");page.reload(wait_until='networkidle')
 def go(route):page.evaluate('(r)=>location.hash="#"+r',route);page.wait_for_timeout(120)
 def click(action):reveal_control(page.locator(f'[data-action="{action}"]').first).click();page.wait_for_timeout(100)
 def record(action,outcome):results.append({'action':action,'verified':outcome})
 go('/app/dashboard');reveal_control(page.locator('.skip-link')).focus();page.keyboard.press('Enter');assert page.evaluate("document.activeElement.id==='page-content'");record('skip-content','Keyboard activation focuses main and retains route')
 for action,target in [('go-backups','backups'),('go-recurring','recurring')]:
  go('/app/dashboard');click(action);page.wait_for_url('**/#/app/'+target);assert page.locator('main h1').count()==1;record(action,'Navigated to '+target)
 go('/app/clients');customer=page.locator('[data-action="new-for-client"]').first.get_attribute('data-id');click('new-for-client');page.wait_for_selector('.editor-form');assert page.locator('[data-client-picker]').input_value()==customer;record('new-for-client','Created persisted draft with selected existing customer')
 go('/app/documents');workspace=page.evaluate(READ)
 for button in page.locator('[data-action="filter-documents"]').all():
  kind=button.get_attribute('data-filter');button.click();actual=page.locator('#documents-results a[href^="#/app/doc/"]').evaluate_all('els=>[...new Set(els.map(e=>e.hash.split("/").pop()))].sort()');expected=sorted(d['id'] for d in workspace['documents'] if kind=='all' or d['kind']==kind);assert actual==expected,(kind,actual,expected)
 record('filter-documents','Every document-kind tab returns exactly the fixture document IDs')
 go('/app/settings');click('open-backup-verify');page.wait_for_url('**/#/app/backups');assert page.locator('#backup-file').is_visible();record('open-backup-verify','Opened real file verification form')
 click('open-storage-settings');page.wait_for_url('**/#/app/settings');click('check-storage-health');assert page.locator('.storage-track').count()==1;estimate=page.evaluate('async()=>navigator.storage.estimate()');assert estimate['quota']>0;record('check-storage-health','Backup link opened the single Settings diagnostics owner; actual origin quota remains positive')
 if page.locator('[data-action="request-storage-persistence"]').count():click('request-storage-persistence')
 state=page.evaluate("async()=>(await import('./src/storage-health.js')).storageHealth().persistence");assert state in ['granted','denied','not-granted','unsupported','unknown'];record('request-storage-persistence','Actual permission result '+state+'; no granted guarantee')
 go('/app/doc/invoice-issued');original_clipboard=page.evaluate('async()=>navigator.clipboard.readText().catch(()=>null)')
 try:
  for action,selector in [('copy-virtual-payment-code','#virtual-payment-code'),('copy-epc-payment-payload','.epc-payload')]:
   expected=page.locator(selector).input_value();assert expected
   if action=='copy-virtual-payment-code':expected=''.join(expected.split());assert len(expected)==54 and expected.isdigit()
   click(action);actual=page.evaluate('async()=>navigator.clipboard.readText()');assert actual.replace('\r\n','\n')==expected,(action,repr(actual),repr(expected));record(action,'Clipboard payload matches; virtual display grouping and native Windows CRLF representation accounted for explicitly')
 finally:
  if original_clipboard is not None:page.evaluate('(value)=>navigator.clipboard.writeText(value)',original_clipboard)
 before=page.evaluate(READ);click('create-payment-reminder');reveal_control(page.locator('[data-form="payment-reminder"] [name="message"]')).fill('Keep this reviewed message')
 page.evaluate("async()=>{const db=await import('./src/db.js');await db.recordInvoicePayment(localStorage.getItem('invoicepico_active'),'invoice-issued',{operationId:'d11-refresh-payment',amountMinorUnits:1000,currency:'EUR',paymentDate:'2026-12-17',method:'bankTransfer'})}")
 click('refresh-reminder-balance');assert page.locator('[data-form="payment-reminder"] [name="message"]').input_value()=='Keep this reviewed message';assert '640.00' in page.locator('[data-form="payment-reminder"]').inner_text();record('refresh-reminder-balance','Re-read committed concurrent payment; €650 → €640; retained unsaved message');click('close-modal')
 with page.expect_download() as downloaded:click('download-reminder-pdf')
 path=Path(tmp)/'reminder.pdf';downloaded.value.save_as(path);pdf=fitz.open(stream=path.read_bytes(),filetype='pdf');assert 'INV-C2-1' in ''.join(pg.get_text() for pg in pdf);assert pdf.page_count>=1;record('download-reminder-pdf','Actual downloaded searchable PDF retains source invoice identity')
 # Source draft avoids touching issued signatures and financial records.
 go('/app/doc/draft');reveal_control(page.locator('[data-signature-field="enabled"]')).check();canvas=page.locator('.signature-canvas');box=canvas.bounding_box();page.mouse.move(box['x']+20,box['y']+30);page.mouse.down();page.mouse.move(box['x']+70,box['y']+60,steps=5);page.mouse.up();page.wait_for_timeout(350)
 def draft():return next(d for d in page.evaluate(READ)['documents'] if d['id']=='draft')
 assert len(draft()['signature']['strokes'])==1;click('signature-undo');assert draft()['signature']['strokes']==[];record('signature-undo','Removed exactly the new synthetic stroke')
 page.mouse.move(box['x']+20,box['y']+30);page.mouse.down();page.mouse.move(box['x']+70,box['y']+60,steps=5);page.mouse.up();click('signature-clear');assert draft()['signature']['strokes']==[];record('signature-clear','Cleared persisted draft strokes')
 reveal_control(page.locator('[data-signature-field="size"]')).select_option('large');click('signature-reset-size');assert draft()['signature']['size']=='medium';record('signature-reset-size','Restored medium size without altering signature geometry rules')
 go('/app/scan');click('start-camera');reveal_control(page.locator('.toast').last).wait_for(state='visible');assert page.locator('#scan-camera').is_hidden();assert page.locator('.toast').count();record('start-camera','Denied/no-device branch provides visible recovery; positive physical camera NOT TESTED')
 reveal_control(page.locator('#scan-text')).fill('Review Ltd\nreview@example.test');click('parse-scan');page.wait_for_selector('#scan-update-contact');assert page.locator('#scan-update-contact').evaluate("e=>!!(e.labels?.length||e.getAttribute('aria-label')||e.getAttribute('aria-labelledby'))")
 for checkbox in page.locator('[data-scan-approved]').all():checkbox.uncheck()
 reveal_control(page.locator('[data-scan-approved="email"]')).check();reveal_control(page.locator('#scan-update-contact')).select_option('client');name=next(c for c in page.evaluate(READ)['clients'] if c['id']=='client')['name'];languages=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(l=>l.code)");prompts=[]
 for language in languages:
  reveal_control(page.locator('[data-interface-language]')).select_option(language);expected=page.evaluate("async l=>(await import('./src/i18n.js')).t('Update saved customer',l)",language)+': '+name+'?';click('update-scan-contact');assert dialogs[-1]==expected,(language,dialogs[-1],expected);customer=next(c for c in page.evaluate(READ)['clients'] if c['id']=='client');assert customer['email']=='review@example.test' and customer['name']==name;prompts.append({'locale':language,'actual':dialogs[-1],'expected':expected})
 record('update-scan-contact','23 exact localized native prompts; only checked email field persisted; original customer name retained')
 reveal_control(page.locator('[data-interface-language]')).select_option('en');go('/app/legal/terms');page.evaluate('()=>{window.__prints=0;window.__nativePrint=window.print;window.print=()=>{window.__prints++;window.__nativePrint()}}');click('print-legal');assert page.evaluate('window.__prints')==1;record('print-legal','Invoked native print function once; physical print dialog/output NOT TESTED')
 go('/app/billing');form=page.locator('[data-form="legal-acknowledgement"]');reveal_control(form.locator('[name="termsAccepted"]')).check();reveal_control(form.locator('[name="privacyAcknowledged"]')).check();click('record-local-ack');ack=page.evaluate("JSON.parse(localStorage.getItem('invoicepico_legal_acknowledgements')).at(-1)");assert ack['selectedTier']=='entrepreneur';assert page.evaluate("async()=>(await import('./src/release-readiness.js')).commercialStateReadiness().overall")=='BLOCKED';record('record-local-ack','Editable local demo acknowledgement only; no commercial authorization')
 for plan in ['simple','advanced','entrepreneur']:
  go('/');reveal_control(page.locator(f'[data-action="start-demo"][data-plan="{plan}"]').first).click();page.wait_for_url('**/#/app/dashboard');assert page.evaluate(READ)['plan']==plan
  if plan!='entrepreneur':
   go('/app/documents');unchanged=page.evaluate(READ);route=page.url
   for language in languages:
    reveal_control(page.locator('[data-interface-language]')).select_option(language);reveal_control(page.locator('[data-action="new-doc"][data-kind="payslip"]')).click();page.wait_for_timeout(30)
    expected=page.evaluate("async l=>{const m=await import('./src/i18n.js');return m.t('{document} requires the {plan} demo plan.',l,{document:m.t('Payroll statement',l),plan:m.t('Entrepreneur',l)})}",language)
    assert page.locator('.toast').last.inner_text()==expected,(plan,language)
    assert page.url==route and page.evaluate(READ)==unchanged
   reveal_control(page.locator('[data-interface-language]')).select_option('en')
 record('new-doc:payslip unavailable','Simple/Advanced ×23 locales: exact localized requirement, unchanged route/workspace; no entitlement change')
 record('start-demo','All three public plan controls enter the corresponding local demo')
 go('/');targets=page.locator('[data-action="scroll"]:visible').evaluate_all('els=>[...new Set(els.map(e=>e.dataset.target))]')
 for target in targets:
  reveal_control(page.locator(f'[data-action="scroll"][data-target="{target}"]:visible').first).click();page.wait_for_timeout(150);assert page.locator('#'+target).evaluate('e=>{const r=e.getBoundingClientRect();return r.top<innerHeight&&r.bottom>0}')
 record('scroll','Every visible landing scroll target actually enters viewport')
 reveal_control(page.locator('[data-action="tour"]').first).click();page.wait_for_url('**/#/signin');record('tour','Public exploration action opens local test entry')
 reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');count=len(page.evaluate("async()=>(await (await import('./src/db.js')).listWorkspaces())"));click('signout');page.wait_for_url('**/#/signin');assert page.evaluate('localStorage.getItem("invoicepico_active")') is None;assert len(page.evaluate("async()=>(await (await import('./src/db.js')).listWorkspaces())"))==count;record('signout','Leaves workspace without deleting local records')
 ids_before=page.evaluate("async()=>(await (await import('./src/db.js')).listWorkspaces()).map(w=>w.id).sort()")
 reveal_control(page.locator('[name="workspaceName"]')).fill('D11 disposable deletion');reveal_control(page.locator('[data-form="create-workspace"] button[type="submit"]')).click();page.wait_for_url('**/#/app/dashboard');disposable=page.evaluate('localStorage.getItem("invoicepico_active")');go('/app/settings');responses.append('dismiss');click('delete-workspace');assert page.evaluate('localStorage.getItem("invoicepico_active")')==disposable
 click('delete-workspace');page.wait_for_url('**/#/signin');assert page.evaluate('localStorage.getItem("invoicepico_active")') is None;assert page.evaluate("async()=>(await (await import('./src/db.js')).listWorkspaces()).map(w=>w.id).sort()")==ids_before;record('delete-workspace','Cancel preserves disposable workspace; confirmation deletes only that workspace and preserves every other ID')
 assert not errors,errors;browser.close()
(OUT/'control-actions.json').write_text(json.dumps({'checks':results,'nativeOcrPrompts':prompts,'pageErrors':errors,'physicalCamera':'NOT TESTED','physicalPrint':'NOT TESTED'},ensure_ascii=False,indent=2),encoding='utf-8');print('PASS',len(results),'additional control kinds; 23 native OCR confirmations')
