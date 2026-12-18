"""Native Chromium status consistency, confirmed payments, filters and cash chart."""
import functools,io,json,os,subprocess,tempfile,threading,zipfile
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent
OUT=Path(os.environ.get('INVOICEPICO_UNIFIED_STATUS_OUTPUT',ROOT/'docs/evidence/unified-invoice-status'));OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
READ="async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
def install(page,tier,state,instance):
 page.evaluate("""async x=>{const f=await import('./tests/invoice_payment_status_fixture.mjs'),db=await import('./src/db.js'),w=f.paymentStatusFixture(x.tier,x.state,'EUR',x.instance);await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/doc/invoice'}""",{'tier':tier,'state':state,'instance':instance})
 page.reload(wait_until='networkidle');page.wait_for_selector('[data-doc-field="status"]')
def go(page,route,selector):
 page.evaluate('r=>location.hash="#"+r',route);page.wait_for_selector(selector)
def row(page,touch):
 return page.locator('.mobile-document' if touch else '.data-table tbody tr').filter(has=page.locator('a.table-title[href="#/app/doc/invoice"]'))
def translated(page,key):return page.evaluate("async k=>{const i=await import('./src/i18n.js');return i.t(k,document.querySelector('[data-interface-language]').value)}",key)
def readable_selection(page):
 assert page.locator('[data-invoice-status-select]').evaluate("""e=>{const s=getComputedStyle(e),c=document.createElement('canvas').getContext('2d');c.font=s.font;return e.clientWidth>=c.measureText(e.selectedOptions[0].textContent).width+parseFloat(s.paddingLeft)+parseFloat(s.paddingRight)+20}"""),'Selected lifecycle caption is clipped'
def check_row(page,touch,key,tone):
 r=row(page,touch);badge=r.locator('[data-effective-status-key]');assert badge.count()==1
 assert badge.get_attribute('data-effective-status-key')==key and badge.inner_text()==translated(page,key)
 assert 'status-'+tone in badge.get_attribute('class')
 if tone=='paid':assert badge.evaluate('e=>getComputedStyle(e).color')=='rgb(18, 107, 79)'
 if tone=='overdue':assert badge.evaluate('e=>getComputedStyle(e).color')=='rgb(155, 41, 64)'
 assert not r.locator('.status-sent').count() if key!='Sent' and tone!='sent' else True
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
def before_screenshots(browser):
 paths=['CompanyToolsCore/src','InvoicePico/src','InvoicePico/assets','InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest','InvoicePico/tests/invoice_payment_status_fixture.mjs']
 archive=subprocess.check_output(['git','archive','--format=zip',os.environ.get('INVOICEPICO_STATUS_BEFORE_REF','843ce07'),*paths],cwd=REPO)
 with tempfile.TemporaryDirectory(prefix='unified-status-before-') as name:
  directory=Path(name).resolve();assert directory.parent==Path(tempfile.gettempdir()).resolve() and directory.name.startswith('unified-status-before-')
  with zipfile.ZipFile(io.BytesIO(archive)) as files:
   assert all((directory/x.filename).resolve().is_relative_to(directory) for x in files.infolist());files.extractall(directory)
  server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(QuietHandler,directory=str(directory)));threading.Thread(target=server.serve_forever,daemon=True).start()
  try:
   c=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');p=c.new_page();p.goto(f'http://127.0.0.1:{server.server_port}/InvoicePico/',wait_until='networkidle');reveal_control(p.locator('[data-interface-language]')).select_option('fi');install(p,'entrepreneur','paid','before')
   assert p.locator('[data-doc-field="status"]').input_value()=='sent';p.screenshot(path=str(OUT/'before-editor-fi.png'))
   go(p,'/app/documents','#documents-results');assert row(p,False).locator('.status-sent').inner_text()=='Lähetetty';p.screenshot(path=str(OUT/'before-documents-fi.png'));c.close()
  finally:server.shutdown();server.server_close()
results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True);before_screenshots(browser)
 for tier in ['simple','advanced','entrepreneur']:
  for touch in [False,True]:
   context=browser.new_context(viewport={'width':390 if touch else 1440,'height':1000},is_mobile=touch,has_touch=touch,reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('fi')
   # The owner's actual flow: Sent -> record full payment -> editor -> Documents -> dashboard -> reload.
   install(page,tier,'unpaid','confirmed-flow');original=page.evaluate(READ)['documents'][0];assert page.locator('[data-doc-field="status"]').input_value()=='sent'
   reveal_control(page.locator('[data-action="open-payment"]')).click();reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click();page.wait_for_selector('[data-form="invoice-payment"]',state='detached')
   assert page.locator('[data-doc-field="status"]').input_value()=='sent';assert page.locator('[data-doc-field="status"] option:checked').inner_text()==translated(page,'Sent');assert page.locator('[data-invoice-effective-status] [data-effective-status-key=Paid]').inner_text()=='Maksettu';assert page.locator('.invoice-payment-card [data-effective-status-key="Paid"]').inner_text()=='Maksettu';readable_selection(page)
   assert page.evaluate(READ)['documents'][0]==original
   if tier=='entrepreneur':page.screenshot(path=str(OUT/f'after-editor-paid-fi-{390 if touch else 1440}.png'))
   go(page,'/app/documents','#documents-results');check_row(page,touch,'Paid','paid')
   if tier=='entrepreneur':page.screenshot(path=str(OUT/f'after-documents-paid-fi-{390 if touch else 1440}.png'))
   for payment_filter,visible in [('paid',True),('unpaid',False),('partial',False),('overdue',False),('settledByCredits',False),('settledByPaymentsAndCredits',False),('all',True)]:
    reveal_control(page.locator('[data-payment-filter]')).select_option(payment_filter);assert (row(page,touch).count()>0)==visible
   go(page,'/app/dashboard','.stat-grid');assert page.locator('.stat-value').nth(0).inner_text()=='€1,000.50';assert page.locator('.stat-value').nth(1).inner_text()=='€0.00';assert page.locator('.stat-value').nth(2).inner_text()=='€0.00';assert not page.locator('.dashboard-overdue-link').count();check_row(page,touch,'Paid','paid');assert float(page.locator('.chart-wrap circle').last.get_attribute('cy'))==20
   page.reload(wait_until='networkidle');check_row(page,touch,'Paid','paid');go(page,'/app/doc/invoice','[data-invoice-status-select]');assert page.locator('[data-invoice-status-select]').input_value()=='sent'
   reveal_control(page.locator('[data-action="reverse-payment"]')).click();form=page.locator('[data-form="payment-reversal"]');reveal_control(form.locator('[name="reason"]')).fill('Synthetic returned payment');reveal_control(form.locator('button[type="submit"]')).click();form.wait_for(state='detached');assert page.locator('[data-invoice-status-select]').input_value()=='sent';assert page.evaluate(READ)['documents'][0]==original
   go(page,'/app/documents','#documents-results');check_row(page,touch,'Sent','sent');go(page,'/app/dashboard','.stat-grid');assert page.locator('.stat-value').nth(0).inner_text()=='€0.00';assert page.locator('.stat-value').nth(1).inner_text()=='€1,000.50';assert float(page.locator('.chart-wrap circle').last.get_attribute('cy'))==206
   # All supported lifecycle/financial states agree across editor/list/dashboard.
   reveal_control(page.locator('[data-interface-language]')).select_option('en');cases=page.evaluate("async()=>(await import('./tests/invoice_payment_status_fixture.mjs')).STATUS_CASES")
   for state,key in cases.items():
    install(page,tier,state,'state-'+state);before=page.evaluate(READ);summary=page.evaluate("async()=>{const w=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'));return (await import('./src/model.js')).calculateInvoiceFinancialSummary(w.documents[0],w.paymentLedger,w.creditAllocations,w.documents,w.id)}")
    assert page.locator('[data-invoice-status-select]').input_value()==before['documents'][0]['status']
    assert page.locator('[data-invoice-status-select] option:checked').inner_text()==translated(page,before['documents'][0]['status'].capitalize())
    assert page.locator('[data-invoice-effective-status] [data-effective-status-key]').count()==(0 if key in ['Draft','Sent','Cancelled'] else 1)
    assert page.locator('.invoice-payment-card .editor-card-head p').count()==0
    assert page.locator('.invoice-payment-card [data-effective-status-key]').get_attribute('data-effective-status-key')==key
    assert page.locator('[data-invoice-status-select] option').evaluate_all('es=>es.map(e=>e.value)')==['draft','sent','cancelled']
    assert page.locator('[data-invoice-status-select] option:disabled').count()==0
    # Even a forged change cannot turn a calculated option into stored lifecycle data.
    selected=page.locator('[data-invoice-status-select]').input_value()
    for value in ['paid','overdue']:
     page.locator('[data-invoice-status-select]').evaluate('(e,v)=>{e.add(new Option(v,v));e.value=v;e.dispatchEvent(new Event("change",{bubbles:true}))}',value);assert page.locator('[data-invoice-status-select]').input_value()==selected;assert page.evaluate(READ)==before
    tone='overdue' if key=='Overdue' else 'paid' if state in ['paid','credit','mixed'] else 'draft' if state=='draft' else 'cancelled' if state=='cancelled' else 'sent'
    go(page,'/app/documents','#documents-results');check_row(page,touch,key,tone)
    for payment_filter in ['paid','unpaid','partial','overdue','settledByCredits','settledByPaymentsAndCredits']:
     reveal_control(page.locator('[data-payment-filter]')).select_option(payment_filter)
     expected=page.evaluate("async x=>{const w=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')),d=w.documents[0],m=await import('./src/model.js'),u=await import('./src/invoice-payment-ui.js');return u.invoiceMatchesPaymentFilter(d,m.calculateInvoiceFinancialSummary(d,w.paymentLedger,w.creditAllocations,w.documents,w.id),x)}",payment_filter)
     assert (row(page,touch).count()>0)==expected,(state,payment_filter)
    reveal_control(page.locator('[data-payment-filter]')).select_option('all');go(page,'/app/dashboard','.stat-grid')
    expected=page.evaluate("async s=>{const m=await import('./src/model.js'),w=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'));return [s.isIssued?s.paidMinorUnits:0,s.isIssued?s.outstandingMinorUnits:0,s.isIssued?s.creditAppliedMinorUnits:0].map(v=>m.formatCurrencyMinorUnits(v,'EUR','en-GB'))}",summary)
    assert page.locator('.stat-value').all_inner_texts()[:3]==expected,(state,expected,page.locator('.stat-value').all_inner_texts());assert bool(page.locator('.dashboard-overdue-link').count())==summary['isOverdue'];assert page.evaluate(READ)==before
   # Every UI language on the two owner-reported effective states, desktop and touch.
   languages=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(l=>l.code)")
   for state,key,value,tone in [('paid','Paid','paid','paid'),('overdue','Overdue','overdue','overdue')]:
    install(page,tier,state,'locale-'+state);before=page.evaluate(READ)
    for language in languages:
     go(page,'/app/doc/invoice','[data-invoice-status-select]');reveal_control(page.locator('[data-interface-language]')).select_option(language);assert page.locator('[data-invoice-status-select]').input_value()=='sent';assert page.locator('[data-invoice-status-select] option:checked').inner_text()==translated(page,'Sent');assert page.locator('[data-invoice-effective-status] [data-effective-status-key]').inner_text()==translated(page,key);readable_selection(page)
     assert page.locator('.invoice-payment-card [data-effective-status-key]').inner_text()==translated(page,key)
     go(page,'/app/documents','#documents-results');check_row(page,touch,key,tone)
     if tier=='entrepreneur' and language=='fi' and state=='overdue':page.screenshot(path=str(OUT/f'after-documents-overdue-fi-{390 if touch else 1440}.png'))
     assert page.evaluate(READ)==before
   reveal_control(page.locator('[data-interface-language]')).select_option('fi');install(page,tier,'paid','responsive')
   widths=[320,375,390,430,768,1024,1440,1920]
   for width in widths:
    page.set_viewport_size({'width':width,'height':1000});readable_selection(page)
    assert page.locator('[data-invoice-status-select]').evaluate('e=>{const a=e.getBoundingClientRect(),b=e.closest(".editor-card").getBoundingClientRect();return a.left>=b.left && a.right<=b.right}')
    go(page,'/app/documents','#documents-results');check_row(page,width<=700,'Paid','paid');go(page,'/app/doc/invoice','[data-invoice-status-select]')
   assert not errors,errors;results.append({'tier':tier,'touch':touch,'confirmedPaymentAndReversal':True,'statusCases':len(cases),'languages':len(languages),'localizedPaidOverdueStates':2,'responsiveWidths':widths,'readableAutomaticSelection':True,'greenPaid':True,'redOverdue':True,'filtersAndDashboard':True,'cashChartAndReversal':True,'snapshotsUnchanged':True,'pageErrors':errors});print('PASS unified status',tier,touch,flush=True);context.close()
 browser.close()
(OUT/'browser-results.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print('PASS unified invoice status in all six tier/device contexts')
