"""Actual preview navigation/zoom/pan and conditional conflict/recovery controls."""
import json, os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')));BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
READ="async()=>await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
results=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for touch in [False,True]:
  context=browser.new_context(viewport={'width':390 if touch else 1440,'height':1000},is_mobile=touch,has_touch=touch,reduced_motion='reduce');page=context.new_page();page.on('dialog',lambda d:d.accept());page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),db=await import('./src/db.js'),w=f.c2Fixture(),draft=w.documents.find(d=>d.id==='draft');draft.client={name:'Preview customer'};draft.lines=Array.from({length:80},(_,i)=>({id:'preview-'+i,description:'Controlled preview row '+i,quantity:1,price:1,taxRate:0,discount:0}));await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}");page.reload(wait_until='networkidle')
  def go(route):page.evaluate('(r)=>location.hash="#"+r',route);page.wait_for_timeout(120)
  def click(action):
   button=page.locator('[data-action="'+action+'"]').first
   if touch:button.tap()
   else:reveal_control(button).click()
   page.wait_for_timeout(70)
  go('/app/doc/draft')
  if touch:click('toggle-preview')
  page.wait_for_function("document.querySelector('[data-preview-canvas=editor]')?.width>0");wrap=page.locator('[data-preview-wrap="editor"]');reveal_control(wrap).scroll_into_view_if_needed();page.wait_for_timeout(100)
  def box():return page.evaluate("()=>{const a=document.querySelector('[data-preview-wrap=editor]').getBoundingClientRect(),b=document.querySelector('[data-preview-canvas=editor]').getBoundingClientRect();return {w:{x:a.x,y:a.y,r:a.right,b:a.bottom,width:a.width,height:a.height},c:{x:b.x,y:b.y,r:b.right,b:b.bottom,width:b.width,height:b.height},zoom:new DOMMatrix(getComputedStyle(document.querySelector('[data-preview-canvas=editor]')).transform).a}}")
  first=box();assert first['zoom']==1
  for k,op in [('x',lambda a,b:a>=b-1),('y',lambda a,b:a>=b-1),('r',lambda a,b:a<=b+1),('b',lambda a,b:a<=b+1)]:assert op(first['c'][k],first['w'][k]),first
  plus=page.locator('[data-action="preview-zoom"][data-viewer="editor"][data-delta="1"]');minus=page.locator('[data-action="preview-zoom"][data-viewer="editor"][data-delta="-1"]');assert minus.is_disabled()
  for _ in range(8):reveal_control(plus).click()
  page.wait_for_function("document.querySelector('[data-action=preview-zoom][data-viewer=editor][data-delta=\"1\"]').disabled && new DOMMatrix(getComputedStyle(document.querySelector('[data-preview-canvas=editor]')).transform).a===3")
  assert plus.is_disabled() and box()['zoom']==3
  if touch:
   cdp=context.new_cdp_session(page);b=wrap.bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2;before=box();cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+70,'y':y+80}]});cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});assert abs(box()['c']['x']-before['c']['x'])>30
  else:
   b=wrap.bounding_box();x=b['x']+b['width']/2;y=b['y']+b['height']/2
   for direction,edges in [(1,['x','y']),(-1,['r','b'])]:
    page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+direction*5000,y+direction*5000,steps=4);page.mouse.up();state=box()
    for edge in edges:assert abs(state['c'][edge]-state['w'][edge])<=1,(edge,state)
  for _ in range(8):reveal_control(minus).click()
  page.wait_for_function("new DOMMatrix(getComputedStyle(document.querySelector('[data-preview-canvas=editor]')).transform).a===1")
  reset=box();assert minus.is_disabled() and reset['zoom']==1
  for edge in ['x','y','r','b']:assert abs(reset['c'][edge]-first['c'][edge])<=1,(edge,first,reset)
  next_page=page.locator('[data-action="preview-page"][data-viewer="editor"][data-delta="1"]');previous=page.locator('[data-action="preview-page"][data-viewer="editor"][data-delta="-1"]');assert next_page.is_enabled() and previous.is_disabled();pages=[page.locator('[data-preview-canvas="editor"]').evaluate('e=>e.toDataURL()')]
  while next_page.is_enabled():reveal_control(next_page).click();pages.append(page.locator('[data-preview-canvas="editor"]').evaluate('e=>e.toDataURL()'))
  assert len(pages)>1 and len(set(pages))==len(pages)
  while previous.is_enabled():reveal_control(previous).click()
  assert page.locator('[data-preview-canvas="editor"]').evaluate('e=>e.toDataURL()')==pages[0]
  results.append({'touch':touch,'previewPages':len(pages),'fitUnclipped':True,'zoom1to3Bounded':True,'panOrTouchChangesPosition':True,'resetReturnsExactFit':True,'everyPageReachable':True})
  if not touch:
   go('/app/doc/draft');reveal_control(page.locator('[data-client-field="name"]')).fill('Keep original name');reveal_control(page.locator('[data-client-field="email"]')).fill('keep@example.test');click('save-doc');before=next(d for d in page.evaluate(READ)['documents'] if d['id']=='draft');click('go-scan');reveal_control(page.locator('#scan-text')).fill('Replacement Ltd\nreplace@example.test');click('parse-scan');click('apply-scan-to-document');page.wait_for_selector('[data-action="scan-cancel-apply"]');click('scan-cancel-apply');assert next(d for d in page.evaluate(READ)['documents'] if d['id']=='draft')==before
   click('return-to-document');page.wait_for_selector('.editor-form');assert page.locator('[data-client-field="email"]').input_value()=='keep@example.test';click('go-scan');reveal_control(page.locator('#scan-text')).fill('Replacement Ltd\nreplace@example.test');click('parse-scan');click('apply-scan-to-document');click('scan-replace-reviewed');page.wait_for_selector('.editor-form');assert page.locator('[data-client-field="email"]').input_value()=='replace@example.test';results.append({'scanCancelPreservedDocument':True,'returnRetainedDraft':True,'replaceReviewedChangedOnlyReviewedContact':True})
   go('/app/doc/invoice-issued');click('create-payment-reminder');reveal_control(page.locator('[data-form="payment-reminder"] [name="message"]')).fill('Cancel this synthetic reminder');reveal_control(page.locator('[data-form="payment-reminder"] button[type="submit"]')).click();page.wait_for_selector('[data-action="cancel-reminder"]');w=page.evaluate(READ);reminder=next(r for r in w['paymentReminders'] if r['message']=='Cancel this synthetic reminder');reveal_control(page.locator('[data-action="cancel-reminder"][data-id="'+reminder['id']+'"]')).click();page.wait_for_timeout(150);after=page.evaluate(READ);assert next(r for r in after['paymentReminders'] if r['id']==reminder['id'])['status']=='cancelled';assert after['paymentLedger']==w['paymentLedger'] and after['creditAllocations']==w['creditAllocations'];results.append({'cancelReminder':True,'financialEventsUnchanged':True})
  # Start an independent fresh page state after committed reminder operations.
  page.reload(wait_until='networkidle');go('/app/settings')
  page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0")
  page.evaluate("async()=>{const db=await import('./src/db.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active'));w.org.city='New stored city';await db.writeWorkspace(w)}")
  assert page.evaluate(READ)['org']['city']=='New stored city'
  reveal_control(page.locator('#settings-form [name="city"]')).fill('Unsaved city')
  page.evaluate("async()=>(await import('./src/storage-health.js')).storageFailure(Object.assign(new Error('Synthetic conflict'),{code:'storage-conflict'}))")
  page.wait_for_selector('[data-action="reload-stored-workspace"]')
  click('reload-stored-workspace')
  page.wait_for_function("document.querySelector('#settings-form [name=city]')?.value==='New stored city'")
  assert page.evaluate(READ)['org']['city']=='New stored city'
  results.append({'touch':touch,'reloadStoredWorkspace':True,'explicitlyDiscardedOnlyUnsavedForm':True})
  context.close()
 context=browser.new_context();context.add_init_script("(()=>{const actual=indexedDB.open.bind(indexedDB);window.__restoreIndexedDb=()=>indexedDB.open=actual;indexedDB.open=()=>{throw new DOMException('Synthetic startup denial','SecurityError')}})()");page=context.new_page();page.goto(BASE);page.wait_for_selector('[data-action="retry-storage-startup"]');page.evaluate('()=>window.__restoreIndexedDb()');reveal_control(page.locator('[data-action="retry-storage-startup"]')).click();page.wait_for_selector('[data-interface-language]');results.append({'retryStorageStartup':True,'nativeIndexedDbRestored':True});context.close();browser.close()
(OUT/'conditional-actions.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print('PASS conditional actions:',json.dumps(results))
