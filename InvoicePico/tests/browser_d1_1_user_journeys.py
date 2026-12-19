"""D.1.1 real UI first/returning/international/finance/recurring/recovery journeys.

Each context is disposable and uses native modules/IndexedDB. Advanced and
Entrepreneur start with an empty production-model fixture (not demo sample data).
Simple starts with the actual public blank-workspace form. Touch is emulation.
"""
import copy, json, os, tempfile, time
from pathlib import Path
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')));OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
READ="async()=>await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
SUMMARY="""async id=>{const d=await import('./src/db.js'),m=await import('./src/model.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active')),v=w.documents.find(x=>x.id===id);return m.calculateInvoiceFinancialSummary(v,w.paymentLedger,w.creditAllocations,w.documents,w.id)}"""
results=[]
with sync_playwright() as p, tempfile.TemporaryDirectory(prefix='d11-ui-') as tmp:
 browser=p.chromium.launch(headless=True)
 for plan,touch in [('simple',False),('advanced',False),('entrepreneur',False),('entrepreneur',True)]:
  label=plan+('-touch' if touch else '-desktop');context=browser.new_context(viewport={'width':390 if touch else 1440,'height':844 if touch else 1000},has_touch=touch,is_mobile=touch,accept_downloads=True,reduced_motion='reduce');page=context.new_page();page.on('dialog',lambda d:d.accept());errors=[];page.on('pageerror',lambda e:errors.append(str(e)));metrics={};actions=[0]
  failed_requests=[];console_errors=[]
  page.on('requestfailed',lambda r:failed_requests.append({'url':r.url,'failure':r.failure}))
  page.on('console',lambda m:console_errors.append(m.text) if m.type=='error' else None)
  def timed(name,operation):
   start=time.perf_counter();value=operation();metrics[name]=round((time.perf_counter()-start)*1000,1);return value
  def click(selector):actions[0]+=1;reveal_control(page.locator(selector).first).click()
  def fill(selector,value):actions[0]+=1;reveal_control(page.locator(selector)).fill(value)
  def select(selector,value):actions[0]+=1;reveal_control(page.locator(selector)).select_option(value)
  def go(route):
   # Use visible app navigation, including mobile More. Direct hashes here
   # would conceal missing mobile destinations (the D.1.1 discovery defect).
   if route=='/signin':click('a[href="#/signin"]:visible')
   else:
    target=page.locator('a[href="#'+route+'"]:visible').filter(has_not=page.locator('[data-action="new-doc"]'))
    if target.count():actions[0]+=1;target.first.click()
    elif route.startswith('/app/doc/'):
     go('/app/documents');click('a[href="#'+route+'"]:visible')
    elif touch:
     click('.mobile-nav a[href="#/app/more"]');click('main a[href="#'+route+'"]:visible')
    else:raise AssertionError(('Missing visible destination',route,page.url))
   page.wait_for_timeout(100)
  def saved():click('[data-action="save-doc"]');page.wait_for_function("document.querySelector('[data-save-state]')?.textContent.length>0")
  def pdf(name,expected):
   with page.expect_download() as download:click('[data-action="download-pdf"]')
   path=Path(tmp)/(label+'-'+name+'.pdf');download.value.save_as(path)
   doc=fitz.open(path);text=' '.join(' '.join(pg.get_text().split()) for pg in doc)
   assert all(term in text for term in expected),(name,expected,text)
   assert all(abs(pg.rect.width-595.28)<1 and abs(pg.rect.height-841.89)<1 for pg in doc)
   if touch or plan=='simple':(OUT/(label+'-'+name+'.pdf')).write_bytes(path.read_bytes())
   return {'pages':len(doc),'searchable':True,'A4':True,'bytes':path.stat().st_size}
  try:
   timed('startupMs',lambda:page.goto(BASE,wait_until='networkidle'));select('[data-interface-language]','fi');go('/signin')
  except Exception:
   (OUT/(label+'-startup-failure.json')).write_text(json.dumps({'url':page.url,'body':page.locator('body').inner_text(),'pageErrors':errors,'consoleErrors':console_errors,'failedRequests':failed_requests},ensure_ascii=False,indent=2),encoding='utf-8');page.screenshot(path=str(OUT/(label+'-startup-failure.png')));raise
  if plan=='simple':
   fill('[name="workspaceName"]','D11 synthetic business');click('[data-form="create-workspace"] button[type="submit"]');page.wait_for_url('**/#/app/dashboard')
  else:
   page.evaluate("""async plan=>{const m=await import('./src/model.js'),db=await import('./src/db.js'),w=m.createWorkspace('D11 synthetic business',plan,'fi');await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}""",plan);page.goto(BASE+'#/app/dashboard',wait_until='networkidle');page.reload(wait_until='networkidle');page.wait_for_selector('.app-shell')
  assert not page.evaluate(READ)['documents'];go('/app/settings')
  for key,value in {'name':'D11 Studio Oy','address':'Testikatu 1','postalCode':'00100','city':'Helsinki','email':'seller@example.test','vatId':'FI12345678','registration':'1234567-8','iban':'FI2112345600000785','bic':'NDEAFIHH'}.items():fill('#settings-form [name="'+key+'"]',value)
  select('#settings-form [name="country"]','Finland');select('[name="paymentProfileCountry"]','FI');select('[name="locale"]','fi-FI');fill('[name="defaultTax"]','25.5');select('[name="defaultDocumentLanguage"]','fi');click('#settings-form button[type="submit"]');page.wait_for_timeout(120)
  assert page.evaluate(READ)['org']['name']=='D11 Studio Oy'
  go('/app/clients');click('[data-action="open-client"]');fill('[data-form="client"] [name="name"]','Müller & Öst GmbH');fill('[data-form="client"] [name="email"]','customer@example.test');fill('[data-form="client"] [name="country"]','Germany');click('[data-form="client"] button[type="submit"]');page.wait_for_selector('[data-action="edit-client"]')
  client=page.evaluate(READ)['clients'][0]['id'];go('/app/catalog');click('[data-action="open-item"]');fill('[data-form="item"] [name="name"]','Consulting Ää');fill('[data-form="item"] [name="unit"]','hours');fill('[data-form="item"] [name="price"]','100');fill('[data-form="item"] [name="taxRate"]','25.5');click('[data-form="item"] button[type="submit"]');page.wait_for_timeout(120);item=page.evaluate(READ)['catalog'][0]['id']
  def new_invoice():
   go('/app/documents');click('[data-action="new-doc"][data-kind="invoice"]');page.wait_for_selector('.editor-form')
  timed('createDraftMs',new_invoice);first_id=page.url.rsplit('/',1)[1];select('[data-client-picker]',client);select('#catalog-pick',item);page.wait_for_function("document.querySelector('[data-line=\"0\"][data-lfield=description]')?.value==='Consulting Ää'");assert page.locator('[data-lfield="description"]').count()==1;fill('[data-line="0"][data-lfield="quantity"]','2');fill('[data-doc-field="issueDate"]','2026-01-01');fill('[data-doc-field="dueDate"]','2026-01-15');select('[data-payment-reference-field="scheme"]','fiDomestic');click('[data-action="generate-payment-reference"]');timed('saveMs',saved)
  first=next(d for d in page.evaluate(READ)['documents'] if d['id']==first_id);assert first['paymentReference']['value'];assert first['documentLanguage']=='fi';assert page.evaluate(SUMMARY,first_id)['totalMinorUnits']==25100
  a_pdf=timed('firstPdfMs',lambda:pdf('first',['LASKU',first['number'],'Consulting Ää','251,00']))
  page.screenshot(path=str(OUT/(label+'-first-invoice.png')),full_page=True)
  # C: interface, customer, profile, currency and document language are independent.
  select('#document-language','de');before=page.evaluate(READ);before_doc=next(d for d in before['documents'] if d['id']==first_id)
  for language in ['et','sv','fi']:
   timed('languageSwitchMs',lambda language=language:select('[data-interface-language]',language));assert page.locator('#document-language').input_value()=='de';assert page.locator('[data-client-picker]').input_value()==client
  saved();c_pdf=pdf('german',['RECHNUNG',first['number'],'Consulting Ää']);assert page.locator('[data-interface-language]').input_value()=='fi';assert page.locator('[data-doc-field="currency"]').input_value()=='EUR'
  # Issue and reopen the same persisted identity.
  select('[data-doc-field="status"]','sent');saved();page.reload(wait_until='networkidle');page.wait_for_selector('.invoice-payment-card');assert page.url.rsplit('/',1)[1]==first_id;assert page.locator('[data-doc-field="number"]').input_value()==first['number']
  # B: returning customer and catalog reuse, measured deliberate actions.
  count=actions[0];timed('returningNewDraftMs',new_invoice);second_id=page.url.rsplit('/',1)[1];select('[data-client-picker]',client);select('#catalog-pick',item);page.wait_for_function("document.querySelector('[data-line=\"0\"][data-lfield=description]')?.value==='Consulting Ää'");assert page.locator('[data-lfield="description"]').count()==1;saved();returning_pdf=pdf('returning',['LASKU','Consulting Ää']);returning_actions=actions[0]-count
  assert second_id!=first_id
  # D: partial payment, issued credit, allocation, overdue reminder, reload history.
  go('/app/doc/'+first_id);click('[data-action="open-payment"]');fill('[data-form="invoice-payment"] [name="amount"]','100,00');fill('[data-form="invoice-payment"] [name="paymentDate"]','2026-01-10');click('[data-form="invoice-payment"] button[type="submit"]');page.wait_for_function("!document.querySelector('[data-form=invoice-payment]')")
  assert page.evaluate(SUMMARY,first_id)['outstandingMinorUnits']==15100
  click('[data-action="create-credit-note"]');reveal_control(page.locator('.credit-selection-row input[type="checkbox"]').first).check();fill('.credit-selection-row input[type="number"]','0.2');fill('[data-form="create-credit-note"] [name="reason"]','Agreed correction');click('[data-form="create-credit-note"] button[type="submit"]');page.wait_for_selector('[data-action="issue-credit-note"]');credit_id=page.url.rsplit('/',1)[1];click('[data-action="issue-credit-note"]');page.wait_for_selector('[data-action="open-credit-allocation"]');click('[data-action="open-credit-allocation"]');fill('[data-form="credit-allocation"] [name="amount"]','25,10');click('[data-form="credit-allocation"] button[type="submit"]');page.wait_for_function("!document.querySelector('[data-form=credit-allocation]')")
  go('/app/doc/'+first_id);assert page.evaluate(SUMMARY,first_id)['outstandingMinorUnits']==12590;click('[data-action="create-payment-reminder"]');fill('[data-form="payment-reminder"] [name="message"]','Please review the outstanding balance.');click('[data-form="payment-reminder"] button[type="submit"]');page.wait_for_selector('[data-action="download-reminder-pdf"]');page.reload(wait_until='networkidle');page.wait_for_selector('.invoice-payment-card');finance=page.evaluate(SUMMARY,first_id);assert finance['paidMinorUnits']==10000 and finance['creditAppliedMinorUnits']==2510 and finance['outstandingMinorUnits']==12590
  # E: explicit recurring draft; no automatic sending; same-period retry idempotent.
  click('[data-action="save-doc-as-recurring"]');fill('[data-form="recurring-template"] [name="templateName"]','Monthly synthetic service');fill('[data-form="recurring-template"] [name="startDate"]','2027-01-31');click('[data-form="recurring-template"] button[type="submit"]');page.wait_for_function("!document.querySelector('[data-form=recurring-template]')");assert len(page.evaluate(READ)['recurringTemplates'])==1;go('/app/recurring');page.wait_for_selector('.recurring-template-card');click('[data-action="review-recurring-invoice"]');page.wait_for_selector('[data-action="confirm-recurring-generation"]');page.screenshot(path=str(OUT/(label+'-recurring-review.png')),full_page=True);click('[data-action="confirm-recurring-generation"]');page.wait_for_selector('.editor-form');generated_id=page.url.rsplit('/',1)[1];assert page.locator('[data-doc-field="status"]').input_value()=='draft'
  retry=page.evaluate("""async id=>{const d=await import('./src/db.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active')),t=w.recurringTemplates[0],r=await d.generateRecurringInvoice(w.id,t.id,'2027-01-31',t.scheduleRevision);return {same:r.invoice.id===id,idempotent:r.idempotent}}""",generated_id);assert retry=={'same':True,'idempotent':True}
  saved();e_pdf=pdf('recurring',['RECHNUNG','Consulting Ää'])
  # F: real downloaded encrypted file, no-write verification, explicit new restore.
  go('/app/backups');password='D11 synthetic passphrase - not personal';fill('#backup-export-password',password);fill('#backup-export-confirm',password)
  with page.expect_download() as download:click('[data-form="backup-export"] button[value="download"]')
  backup=Path(tmp)/(label+'.ipbackup');download.value.save_as(backup);original=page.evaluate(READ);original_id=original['id'];ws_count=page.evaluate("async()=>(await (await import('./src/db.js')).listWorkspaces()).length")
  reveal_control(page.locator('#backup-file')).set_input_files(str(backup));fill('#backup-import-password',password);click('[data-form="backup-import"] button[type="submit"]');page.wait_for_selector('[data-action="confirm-backup-restore"]');assert page.evaluate("async()=>(await (await import('./src/db.js')).listWorkspaces()).length")==ws_count;assert page.evaluate(READ)==original
  if page.locator('#backup-review-ack').count():reveal_control(page.locator('#backup-review-ack')).check()
  click('[data-action="confirm-backup-restore"]');page.wait_for_function('(old)=>localStorage.getItem("invoicepico_active")!==old',arg=original_id);page.wait_for_timeout(150);restored=page.evaluate(READ);assert restored['id']!=original_id;assert restored['plan']==plan
  # C.2 deliberately remaps workspace-scoped links on new-copy restore; the
  # existing startup normalization omits absent optional OCR agreement objects.
  # Permit only these named compatibility transformations, then compare exactly.
  expected=copy.deepcopy(original)
  def remap_links(value):
   if isinstance(value,dict):
    for key,item in value.items():
     if key=='workspaceId' and item==original_id:value[key]=restored['id']
     else:remap_links(item)
   elif isinstance(value,list):
    for item in value:remap_links(item)
  remap_links(expected)
  for key in ['paymentLedger','creditAllocations','paymentReminders','recurringTemplates']:
   for record in expected[key]:record['workspaceId']=restored['id']
  for doc in expected['documents']:
   for key in ['paymentReferenceAgreementSnapshot','paymentReferenceAgreementOverride']:
    if key in doc and doc[key] is None:del doc[key]
  for key in ['documents','paymentLedger','creditAllocations','paymentReminders','recurringTemplates','clients','catalog']:
   if restored[key]!=expected[key]:(OUT/'restore-comparison-failure.json').write_text(json.dumps({'case':label,'key':key,'before':expected,'after':restored},ensure_ascii=False,indent=2),encoding='utf-8')
   assert restored[key]==expected[key],(label,key)
  expected_finance=copy.deepcopy(finance);remap_links(expected_finance);assert page.evaluate(SUMMARY,first_id)==expected_finance
  verified_records=False
  if page.locator('[data-action="verify-restored-records"]').count():
   snapshot=page.evaluate(READ);click('[data-action="verify-restored-records"]');assert page.evaluate(READ)==snapshot;verified_records=True
  page.reload(wait_until='networkidle');context.set_offline(True);page.reload(wait_until='domcontentloaded');page.wait_for_selector('main');go('/app/doc/'+first_id);page.wait_for_selector('.invoice-payment-card');assert page.evaluate(SUMMARY,first_id)==expected_finance;assert page.locator('[data-interface-language]').input_value()=='fi';context.set_offline(False)
  results.append({'case':label,'A':a_pdf,'B':{'actions':returning_actions,'pdf':returning_pdf},'C':c_pdf,'D':{'summary':finance,'historyPersisted':True,'credit':credit_id},'E':{'pdf':e_pdf,'retry':retry},'F':{'verifiedWithoutWrites':True,'newWorkspace':True,'exactRecordsAfterDocumentedRemap':True,'offlineRestart':True,'visibleVerifyRecordsActionChecked':verified_records},'G':{'touchEmulation':touch,'physicalDevice':False},'timingsMs':metrics,'errors':errors});assert not errors,errors;print('PASS',label,flush=True);context.close()
 browser.close()
(OUT/'user-journeys.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
