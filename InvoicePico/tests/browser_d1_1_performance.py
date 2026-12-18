"""Small quiet measurement, native app/DB/PDF, no trace or performance patching."""
import json, os, statistics, time
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')))
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
runs=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for iteration in range(3):
  context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True);page=context.new_page();requests=[];page.on('request',lambda r:requests.append(r.url));metrics={}
  def timed(name,operation):
   start=time.perf_counter();v=operation();page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');metrics[name]=round((time.perf_counter()-start)*1000,1);return v
  timed('startupLandingMs',lambda:page.goto(BASE,wait_until='networkidle'));reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'")
  def open_workspace():reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');page.wait_for_selector('main h1')
  timed('dashboardMs',open_workspace)
  def create():reveal_control(page.locator('.app-topbar [data-action="new-doc"]')).click();page.wait_for_selector('.editor-form')
  timed('newDraftMs',create);doc_id=page.url.rsplit('/',1)[1]
  reveal_control(page.locator('[data-client-picker]')).select_option('demo-entrepreneur-c1');reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('D11 quiet performance service');reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('100')
  def save():
   reveal_control(page.locator('[data-action="save-doc"]')).click();page.wait_for_function("async id=>{const w=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'));return w.documents.find(d=>d.id===id)?.lines[0].price===100}",arg=doc_id)
  timed('committedSaveMs',save)
  input_before=page.locator('[data-line="0"][data-lfield="description"]').element_handle()
  timed('languageSwitchMs',lambda:reveal_control(page.locator('[data-interface-language]')).select_option('fi'));assert input_before.evaluate('e=>e.isConnected');assert page.locator('[data-line="0"][data-lfield="description"]').input_value()=='D11 quiet performance service'
  def preview():reveal_control(page.locator('[data-preview-canvas="editor"]')).wait_for();page.wait_for_function("document.querySelector('[data-preview-canvas=editor]').width>0")
  timed('previewAlreadyLiveMs',preview)
  def export():
   with page.expect_download() as downloaded:reveal_control(page.locator('[data-action="download-pdf"]').first).click()
   assert downloaded.value.suggested_filename.endswith('.pdf')
  timed('pdfExportMs',export)
  reveal_control(page.locator('.sidebar a[href="#/app/documents"]')).click();page.wait_for_selector('#documents-results')
  def open_editor():reveal_control(page.locator(f'a[href="#/app/doc/{doc_id}"]:visible').first).click();page.wait_for_selector('.editor-form')
  timed('reopenEditorMs',open_editor)
  ocr=[u for u in requests if any(x in u.lower() for x in ['tesseract','traineddata','ocr-core'])]
  assert not ocr,ocr
  runs.append({'iteration':iteration+1,'metrics':metrics,'ocrAssetsWithoutOcrUse':ocr,'editorDomPreservedOnLanguageChange':True,'note':'End-to-end automation latency, includes two paint frames; no speedup or phone-performance claim'});context.close()
 browser.close()
report={'runs':runs,'medianMs':{k:statistics.median(r['metrics'][k] for r in runs) for k in runs[0]['metrics']},'comparison':'No controlled before/after benchmark; no improvement claim','previewScope':'Existing synchronous A4 canvas ready, not PDF generation'}
(OUT/'performance-product.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(report['medianMs'],indent=2))
