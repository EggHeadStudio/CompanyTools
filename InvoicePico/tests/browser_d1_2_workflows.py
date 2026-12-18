"""Comparable A–E workflow measurements from actual visible UI actions.

Baseline is immutable 465a9f9, served from an isolated archive. Interaction counts
include control clicks, input edits and select changes; route/modal events are
reported separately. No owner browser profile, injected financial shortcuts or
claimed physical-device timing is used.
"""
import functools,io,json,os,subprocess,tempfile,threading,time,zipfile
from pathlib import Path
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from contextlib import contextmanager
from playwright.sync_api import sync_playwright
from ux_controls import reveal_control
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent
PHASE='baseline' if '--baseline' in __import__('sys').argv else 'final'
OUT=Path(os.environ.get('INVOICEPICO_WORKFLOW_OUTPUT',ROOT/'docs/evidence/d1_2'/PHASE/'workflows'));OUT.mkdir(parents=True,exist_ok=True)
READ="async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
@contextmanager
def site():
 if PHASE=='final':yield os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/');return
 archive=subprocess.check_output(['git','archive','--format=zip','465a9f9','InvoicePico/src','InvoicePico/assets','InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest','CompanyToolsCore/src'],cwd=REPO)
 with tempfile.TemporaryDirectory(prefix='d12-workflow-before-') as name:
  directory=Path(name).resolve();assert directory.parent==Path(tempfile.gettempdir()).resolve() and directory.name.startswith('d12-workflow-before-')
  with zipfile.ZipFile(io.BytesIO(archive)) as files:
   assert all((directory/x.filename).resolve().is_relative_to(directory) for x in files.infolist());files.extractall(directory)
  class Handler(SimpleHTTPRequestHandler):
   def log_message(self,*args):pass
  server=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(directory)));threading.Thread(target=server.serve_forever,daemon=True).start()
  try:yield f'http://127.0.0.1:{server.server_port}/InvoicePico/'
  finally:server.shutdown();server.server_close()
with site() as BASE,sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True);results=[]
 for tier,touch in [('simple',False),('advanced',False),('entrepreneur',False),('entrepreneur',True)]:
  label=tier+('-touch' if touch else '-desktop');c=browser.new_context(viewport={'width':390 if touch else 1440,'height':1000},has_touch=touch,is_mobile=touch,reduced_motion='reduce',accept_downloads=True);p=c.new_page();events=[];native_dialogs=[];errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:(native_dialogs.append(d.message),d.accept()))
  p.expose_function('__d12Event',lambda e:events.append(e))
  p.add_init_script("""(()=>{const send=(kind,target)=>window.__d12Event({kind,route:location.hash,control:target?.dataset?.action||target?.name||target?.dataset?.docField||target?.dataset?.lfield||target?.textContent?.trim().slice(0,100)||''});document.addEventListener('click',e=>{const el=e.target.closest('button,a,summary');if(el&&!el.matches('a[download]'))send('click',el)},true);document.addEventListener('input',e=>{if(e.target.matches('input:not([type=file]),textarea'))send('edit',e.target)},true);document.addEventListener('change',e=>{if(e.target.matches('select'))send('select',e.target)},true);window.addEventListener('hashchange',()=>send('route'));document.addEventListener('DOMContentLoaded',()=>{let prior;new MutationObserver(()=>{const form=document.querySelector('#modal-root .modal form');if(form&&form!==prior)send('modal',form);prior=form}).observe(document.body,{childList:true,subtree:true})})})();""")
  p.goto(BASE,wait_until='networkidle');reveal_control(p.locator('[data-interface-language]')).select_option('fi');reveal_control(p.locator('a[href="#/signin"]:visible').first).click()
  if tier=='simple':reveal_control(p.locator('[name="workspaceName"]')).fill('D12 synthetic business');reveal_control(p.locator('[data-form="create-workspace"] button[type="submit"]')).click();p.wait_for_url('**/#/app/dashboard')
  else:
   p.evaluate("""async tier=>{const m=await import('./src/model.js'),db=await import('./src/db.js'),w=m.createWorkspace('D12 synthetic business',tier,'fi');await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/dashboard'}""",tier);p.reload(wait_until='networkidle');p.wait_for_selector('.stat-grid')
  p.wait_for_selector('.stat-grid');p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
  def control(selector):return reveal_control(p.locator(selector).first)
  def click(selector):control(selector).click()
  def fill(selector,value):control(selector).fill(value)
  def select(selector,value):control(selector).select_option(value)
  def go(target):
   link=p.locator(f'a[href="#{target}"]:visible').filter(has_not=p.locator('[data-action="new-doc"]'))
   if not link.count() and touch:
    click('.mobile-nav a[href="#/app/'+('settings' if PHASE=='baseline' else 'more')+'"]');link=p.locator(f'main a[href="#{target}"]:visible');link.first.wait_for(state='visible')
   assert link.count(),('Missing visible route',target,p.url);link.first.click();p.wait_for_url('**/#'+target)
  def save():click('[data-action="save-doc"]');p.wait_for_function("document.querySelector('[data-save-state]')?.dataset.state==='saved'")
  def export():
   with p.expect_download() as downloaded:click('[data-action="download-pdf"]')
   assert downloaded.value.suggested_filename.endswith('.pdf')
  def measure(name,operation):
   start=len(events);dialogs=len(native_dialogs);at=time.perf_counter();operation();p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');subset=events[start:]
   result={'name':name,'interactions':sum(e['kind'] in ['click','edit','select'] for e in subset),'routeChanges':sum(e['kind']=='route' for e in subset),'modalOpenings':sum(e['kind']=='modal' for e in subset),'nativeConfirmations':len(native_dialogs)-dialogs,'seconds':round(time.perf_counter()-at,3),'events':subset};return result
  def first_invoice():
   if PHASE=='baseline':go('/app/settings');scope='#settings-form'
   else:click('.app-topbar [data-action="new-doc"]');p.wait_for_selector('.editor-form');click('[data-action="editor-company"]');scope='[data-form="company-profile"]'
   for key,value in {'name':'D12 Studio Oy','address':'Testikatu 1','postalCode':'00100','city':'Helsinki','email':'seller@example.test'}.items():fill(scope+' [name="'+key+'"]',value)
   select(scope+' [name="country"]','Finland');click(scope+' button[type="submit"]')
   if PHASE=='baseline':go('/app/clients');click('[data-action="open-client"]')
   else:p.wait_for_selector('[data-form="company-profile"]',state='detached');click('[data-action="editor-new-client"]')
   fill('[data-form="client"] [name="name"]','Customer Ää');click('[data-form="client"] button[type="submit"]');p.wait_for_selector('[data-form="client"]',state='detached')
   if PHASE=='baseline':go('/app/documents');click('[data-action="new-doc"][data-kind="invoice"]');p.wait_for_selector('.editor-form');select('[data-client-picker]',p.evaluate(READ)['clients'][0]['id'])
   fill('[data-line="0"][data-lfield="description"]','Manual service Ää');fill('[data-line="0"][data-lfield="price"]','100');fill('[data-line="0"][data-lfield="quantity"]','2');save();export()
  workflows=[measure('A — blank workspace to first PDF without a catalog',first_invoice)];first=p.url.rsplit('/',1)[1]
  go('/app/catalog');click('[data-action="open-item"]');fill('[data-form="item"] [name="name"]','Catalog service Ää');fill('[data-form="item"] [name="price"]','100');click('[data-form="item"] button[type="submit"]');p.wait_for_selector('[data-form="item"]',state='detached');item=p.evaluate(READ)['catalog'][0]['id'];client=p.evaluate(READ)['clients'][0]['id'];go('/app/documents');click(f'a[href="#/app/doc/{first}"]:visible');p.wait_for_selector('.editor-form')
  def returning():
   go('/app/documents');click('[data-action="new-doc"][data-kind="invoice"]');p.wait_for_selector('.editor-form');select('[data-client-picker]',client);select('#catalog-pick',item)
   if PHASE=='baseline':p.wait_for_selector('[data-line="1"]');click('[data-action="remove-line"][data-index="0"]')
   else:p.wait_for_function("document.querySelector('[data-line=\"0\"][data-lfield=description]')?.value==='Catalog service Ää'");assert p.locator('[data-lfield="description"]').count()==1
   save();export()
  workflows.append(measure('B — existing customer/catalog to PDF, historical seven-action scope',returning));invoice=p.url.rsplit('/',1)[1]
  def collect():
   fill('[data-doc-field="dueDate"]','2099-12-31');select('[data-doc-field="status"]','sent');save();click('[data-action="open-payment"]');click('[data-form="invoice-payment"] button[type="submit"]');p.wait_for_selector('[data-form="invoice-payment"]',state='detached');assert p.locator('[data-invoice-status-select]').input_value()==('paid' if PHASE=='baseline' else 'sent');assert p.locator('[data-invoice-effective-status] [data-effective-status-key=Paid]').count()==1;go('/app/documents');assert p.locator('[data-effective-status-key="Paid"]:visible').count();click(f'a[href="#/app/doc/{invoice}"]:visible');p.wait_for_selector('.editor-form')
  workflows.append(measure('C — issue and collect the outstanding invoice',collect))
  def international():
   select('#document-language','de');save();export();assert p.locator('[data-interface-language]').input_value()=='fi';assert p.locator('[data-doc-field="currency"]').input_value()=='EUR'
  # Language independence is measured on the editable first draft, never by rewriting the issued snapshot.
  go('/app/documents');click(f'a[href="#/app/doc/{first}"]:visible');p.wait_for_selector('.editor-form');workflows.append(measure('D — independent German document in Finnish UI',international))
  def mobile_destinations():
   for destination in ['catalog','recurring','scan','settings','backups','billing','help']:
    go('/app/'+destination);p.wait_for_selector('main h1')
  workflows.append(measure('E — visible essential navigation',mobile_destinations))
  assert not errors,errors;results.append({'tier':tier,'touch':touch,'workflows':workflows,'errors':errors,'timingLimit':'Automation elapsed time under shared machine load; no controlled speedup claim'});(OUT/'results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS workflows',PHASE,label,flush=True);c.close()
 browser.close()
(OUT/'results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False),encoding='utf-8')
