"""Quiet native measurements of the changed workflows; no speedup claim."""
import json,os,statistics,time
from pathlib import Path
from playwright.sync_api import sync_playwright
from ux_controls import reveal_control
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/d1_2/final';BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
runs=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True)
 for iteration in range(3):
  c=b.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True);p=c.new_page();p.on('dialog',lambda d:d.accept());metrics={}
  def timed(name,operation):
   start=time.perf_counter();value=operation();p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');metrics[name]=round((time.perf_counter()-start)*1000,1);return value
  def click(selector):reveal_control(p.locator(selector).first).click()
  timed('startupMs',lambda:p.goto(BASE,wait_until='networkidle'));p.locator('[data-interface-language]').select_option('en');p.evaluate("location.hash='#/signin'");click('[data-action="open-demo"][data-plan="entrepreneur"]');p.wait_for_url('**/#/app/dashboard')
  def documents():click('.sidebar a[href="#/app/documents"]');p.wait_for_selector('#documents-results')
  timed('documentsMs',documents)
  def create():click('.app-topbar [data-action="new-doc"]');p.wait_for_selector('.editor-form')
  timed('createDraftMs',create);doc_id=p.url.rsplit('/',1)[1]
  def customer():
   click('[data-action="editor-new-client"]');p.locator('[data-form="client"] [name="name"]').fill('D12 measured customer Ää');click('[data-form="client"] button[type="submit"]');p.wait_for_selector('[data-form="client"]',state='detached')
  timed('createAndSelectCustomerMs',customer)
  def catalog():
   p.locator('#catalog-pick').select_option(index=1);p.wait_for_function("document.querySelector('[data-line=\"0\"][data-lfield=description]')?.value.length>0")
  timed('firstCatalogSelectionMs',catalog)
  def save():click('[data-action="save-doc"]');p.wait_for_function("document.querySelector('[data-save-state]')?.dataset.state==='saved'")
  timed('committedSaveMs',save)
  handle=p.locator('[data-lfield="description"]').first.element_handle();timed('languageSwitchMs',lambda:p.locator('[data-interface-language]').select_option('fi'));assert handle.evaluate('e=>e.isConnected')
  timed('paymentDisclosureMs',lambda:click('[data-ux-section="payment"] > summary'))
  def issue():p.locator('[data-doc-field="status"]').select_option('sent');save();assert p.locator('[data-invoice-status-select]').input_value()=='sent'
  timed('issueAndCommitMs',issue)
  timed('openPaymentMs',lambda:click('[data-action="open-payment"]'));p.wait_for_selector('[data-form="invoice-payment"]');click('[data-action="close-modal"]')
  def preview():p.wait_for_function("document.querySelector('[data-preview-canvas=editor]').width>0");click('[data-viewer="editor"][data-action="preview-zoom"][data-delta="1"]');click('[data-viewer="editor"][data-action="preview-zoom"][data-delta="-1"]')
  timed('previewZoomAndFitMs',preview)
  def export():
   with p.expect_download() as downloaded:click('[data-action="download-pdf"]')
   assert downloaded.value.suggested_filename.endswith('.pdf')
  timed('exportPdfMs',export);documents()
  def reopen():click(f'a[href="#/app/doc/{doc_id}"]:visible');p.wait_for_selector('.editor-form')
  timed('returnToEditorMs',reopen)
  def settings():click('.sidebar a[href="#/app/settings"]');p.wait_for_selector('#settings-form')
  timed('settingsMs',settings);timed('settingsPaymentDisclosureMs',lambda:click('[data-ux-section="payment"] > summary'));c.close();runs.append({'iteration':iteration+1,'metrics':metrics,'documentDomRetainedOnLanguageChange':True})
 b.close()
report={'runs':runs,'medianMs':{key:statistics.median(r['metrics'][key] for r in runs) for key in runs[0]['metrics']},'measurement':'Native UI and IndexedDB; elapsed automation latency includes two paint frames; no controlled before/after speedup or physical-phone claim'}
(OUT/'performance-d1_2.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print('PASS quiet changed-workflow measurements',report['medianMs'])
