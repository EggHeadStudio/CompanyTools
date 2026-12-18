"""D.1.2 native UI acceptance; isolated profiles and real IndexedDB only."""
import json, os, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
PHASE='baseline' if '--baseline' in sys.argv else 'final'
OUT=Path(os.environ.get('INVOICEPICO_UX_OUTPUT',ROOT/'docs/evidence/d1_2'/PHASE/'ux'));OUT.mkdir(parents=True,exist_ok=True)
READ="async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 for touch in [False,True]:
  width=390 if touch else 1440
  c=browser.new_context(viewport={'width':width,'height':1000},has_touch=touch,is_mobile=touch,reduced_motion='reduce')
  p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept())
  p.goto(BASE,wait_until='networkidle')
  p.evaluate("""async()=>{const f=await import('./tests/invoice_payment_status_fixture.mjs'),db=await import('./src/db.js'),m=await import('./src/model.js'),w=f.paymentStatusFixture('entrepreneur','unpaid','EUR','d12');w.catalog=[{id:'item',name:'Consulting Ää',description:'',unit:'hours',price:100,taxRate:25.5}];w.clients=[{...m.emptyClient(),id:'client',name:'Customer Ää',email:'synthetic@example.test'}];await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/dashboard'}""")
  p.reload(wait_until='networkidle');p.wait_for_selector('.stat-grid')
  def go(route,selector):
   p.evaluate('r=>location.hash="#"+r',route);p.wait_for_selector(selector)
  def shot(name):
   p.locator('.toast').wait_for(state='hidden')
   p.screenshot(path=str(OUT/f'{name}-{width}.png'),full_page=False)
  for route,selector in [('dashboard','.stat-grid'),('documents','#documents-results'),('settings','#settings-form'),('backups','[data-form="backup-export"]'),('doc/invoice','.editor-form')]:
   go('/app/'+route,selector);shot(route.replace('/','-'))
  p.locator('[data-action="open-payment"]').click();p.wait_for_selector('[data-form="invoice-payment"]');shot('payment-dialog');p.locator('[data-action="close-modal"]').click()
  if PHASE=='baseline':
   go('/app/clients','[data-action="open-client"]');p.locator('[data-action="open-client"]').first.click();shot('customer-dialog');p.locator('[data-action="close-modal"]').click()
   if touch:p.locator('.mobile-nav a').last.click();shot('more')
  else:
   def open_section(key):
    section=p.locator(f'details[data-ux-section="{key}"]').first
    if not section.get_attribute('open')=='' :
     if not section.evaluate('e=>e.open'):section.locator(':scope > summary').click()
   def saved():p.locator('[data-action="save-doc"]').click();p.wait_for_function("document.querySelector('[data-save-state]')?.dataset.state==='saved'",timeout=15000)
   def new_doc():
    old=p.locator('.editor-form').element_handle() if p.locator('.editor-form').count() else None
    p.locator('.app-topbar [data-action="new-doc"]').click()
    if old:p.wait_for_function('e=>!e.isConnected',arg=old)
    p.wait_for_selector('.editor-form');return p.url.rsplit('/',1)[1]
   p.locator('[data-interface-language]').first.select_option('en')
   doc_id=new_doc()
   p.locator('[data-doc-field="number"]').fill('D12-draft-Ää')
   p.locator('[data-line="0"][data-lfield="description"]').fill('Preserved manual row')
   p.locator('[data-line="0"][data-lfield="price"]').fill('0')
   client_count=len(p.evaluate(READ)['clients'])
   p.locator('[data-action="editor-new-client"]').click();f=p.locator('[data-form="client"]')
   f.locator('[name="name"]').fill('Cancelled customer')
   p.locator('[data-action="close-modal"]').click();f.wait_for(state='detached')
   assert len(p.evaluate(READ)['clients'])==client_count
   assert p.locator('[data-doc-field="number"]').input_value()=='D12-draft-Ää'
   assert p.locator('[data-line="0"][data-lfield="description"]').input_value()=='Preserved manual row'
   p.locator('[data-action="editor-new-client"]').click();f=p.locator('[data-form="client"]')
   f.locator('button[type="submit"]').click();assert f.is_visible() and f.locator('[name="name"]').evaluate('e=>!e.validity.valid')
   assert len(p.evaluate(READ)['clients'])==client_count
   f.locator('[name="name"]').fill('New customer Ää')
   f.locator('[name="email"]').fill('invalid-email');f.locator('button[type="submit"]').click()
   assert f.is_visible() and f.locator('[name="email"]').evaluate('e=>!e.validity.valid')
   assert p.locator('[data-line="0"][data-lfield="price"]').input_value()=='0'
   f.locator('[name="email"]').fill('new-customer@example.test')
   p.locator('[data-interface-language]').first.select_option('fi')
   assert f.locator('[name="name"]').input_value()=='New customer Ää'
   shot('customer-dialog')
   f.evaluate('e=>{e.requestSubmit();e.requestSubmit()}');f.wait_for(state='detached')
   p.wait_for_function("async count=>(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))).clients.length===count",arg=client_count+1)
   assert p.locator('[data-client-field="name"]').input_value()=='New customer Ää'
   assert p.locator('[data-doc-field="number"]').input_value()=='D12-draft-Ää'
   p.locator('#catalog-pick').select_option('item');p.wait_for_selector('[data-line="1"]')
   assert p.locator('[data-line="0"][data-lfield="description"]').input_value()=='Preserved manual row'
   assert len(next(d for d in p.evaluate(READ)['documents'] if d['id']==doc_id)['lines'])==2
   # Untouched initial line is replaced, and subsequent selections append.
   fresh=new_doc();p.locator('[data-client-picker]').select_option('client')
   p.locator('[data-interface-language]').first.select_option('de');p.reload(wait_until='networkidle');p.wait_for_selector('#catalog-pick')
   p.locator('#catalog-pick').select_option('')
   assert p.locator('[data-lfield="description"]').count()==1 and p.locator('[data-lfield="description"]').input_value()==''
   p.locator('#catalog-pick').select_option('item');p.wait_for_function("document.querySelector('[data-line=\"0\"][data-lfield=description]')?.value==='Consulting Ää'")
   assert p.locator('[data-lfield="description"]').count()==1
   p.locator('#catalog-pick').select_option('item');p.wait_for_selector('[data-line="1"]')
   assert p.locator('[data-lfield="description"]').count()==2
   # Explicit unchanged zero input is still an edit, even after reload.
   intentional=new_doc();p.locator('[data-line="0"][data-lfield="price"]').fill('0');saved();p.reload(wait_until='networkidle');p.wait_for_selector('#catalog-pick')
   p.locator('#catalog-pick').select_option('item');p.wait_for_selector('[data-line="1"]')
   assert p.locator('[data-line="0"][data-lfield="price"]').input_value()=='0'
   # Contextual company editing does not navigate away or lose the current invoice.
   p.locator('[data-action="editor-company"]').click();p.locator('[data-form="company-profile"] [name="name"]').fill('Issuer Ää')
   p.locator('[data-form="company-profile"] button[type="submit"]').click();p.wait_for_selector('[data-form="company-profile"]',state='detached')
   assert p.url.endswith('/'+intentional);assert p.locator('[data-lfield="description"]').count()==2
   go('/app/settings','#settings-form')
   assert p.locator('#settings-form').count()==1 and p.locator('[data-action="save-settings"]').count()==0
   for key in ['company','payment','appearance','region','advanced']:assert p.locator(f'[data-ux-section="{key}"]').count()==1
   open_section('payment');open_section('swedish-agreement')
   p.locator('[name="swedishOcrMode"]').select_option('ocr4');p.locator('[name="swedishOcrLengths"]').fill('12, 14')
   p.locator('[name="paymentProfileCountry"]').select_option('FI')
   open_section('region');p.locator('[name="defaultDocumentLanguage"]').select_option('de')
   p.locator('[data-settings-interface-language]').select_option('et')
   assert p.locator('[data-interface-language]').input_value()=='et'
   assert p.locator('[name="swedishOcrLengths"]').input_value()=='12, 14'
   p.locator('[data-interface-language]').first.select_option('fi')
   assert p.locator('[name="swedishOcrLengths"]').input_value()=='12, 14'
   assert p.locator('[name="defaultDocumentLanguage"]').input_value()=='de'
   p.locator('#settings-form button[type="submit"]').click();p.wait_for_function("async()=>{const w=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'));return w.settings.swedishOcrAgreement?.fixedLengths.join(',')==='12,14'}")
   open_section('region');p.locator('[data-settings-interface-language]').select_option('fi')
   assert p.locator('[data-interface-language]').input_value()=='fi'
   assert p.locator('[name="defaultDocumentLanguage"]').input_value()=='de'
   p.wait_for_function("document.querySelector('[data-save-state]')?.dataset.state==='saved'")
   for w in [320,375,390,430,768,1024,1440,1920,width]:
    p.set_viewport_size({'width':w,'height':1000})
    p.wait_for_function("()=>{const a=document.querySelector('[data-preview-canvas=settings]').getBoundingClientRect(),b=document.querySelector('[data-preview-wrap=settings]').getBoundingClientRect();return a.width>0&&a.height>0&&a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1}")
   shot('settings-groups')
   go('/app/more','.more-grid');shot('more')
   for target in ['dashboard','documents','clients','catalog','recurring','scan','settings','backups','billing','help','legal']:
    link=p.locator(f'.more-grid a[href="#/app/{target}"]');assert link.is_visible();link.click();p.wait_for_url('**/#/app/'+target);p.wait_for_selector('main h1')
    if touch:
     p.locator('.mobile-nav a[href="#/app/more"]').click();p.wait_for_selector('.more-grid')
     p.wait_for_function('(target)=>document.activeElement?.getAttribute("href")==="#/app/"+target',arg=target)
    else:go('/app/more','.more-grid')
   # All preview controls retain a 44px hit area and A4 fits each small viewport.
   go('/app/doc/'+fresh,'.editor-form')
   for w in [320,375,390,430,768,1024,1440,1920]:
    p.set_viewport_size({'width':w,'height':900})
    if w<=700 and not p.locator('#preview-panel').is_visible():p.locator('[data-action="toggle-preview"]').click()
    p.locator('[data-preview-wrap="editor"]').scroll_into_view_if_needed();p.wait_for_timeout(120)
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),w
    for button in p.locator('#preview-host button').all():
     box=button.bounding_box();assert box['width']>=44 and box['height']>=44,(w,box)
    assert p.locator('[data-preview-canvas="editor"]').evaluate("e=>{const a=e.getBoundingClientRect(),b=e.parentElement.getBoundingClientRect();return a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1}"),w
   p.set_viewport_size({'width':width,'height':1000});p.locator('[data-preview-wrap="editor"]').scroll_into_view_if_needed()
   p.wait_for_function("()=>{const a=document.querySelector('[data-preview-canvas=editor]').getBoundingClientRect(),b=document.querySelector('[data-preview-wrap=editor]').getBoundingClientRect();return a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1}")
   shot('preview-fit')
   p.locator('[data-viewer="editor"][data-action="preview-zoom"][data-delta="1"]').click();shot('preview-zoom')
   p.locator('[data-viewer="editor"][data-action="preview-zoom"][data-delta="-1"]').click()
   # Landscape reflow and a scoped 200% text enlargement on the new navigation.
   go('/app/more','.more-grid');p.set_viewport_size({'width':844,'height':390});assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');shot('more-landscape')
   p.set_viewport_size({'width':390,'height':844});p.locator('[data-interface-language]').first.select_option('de')
   enlarged=p.locator('.more-grid').evaluate("""root=>{const w=document.createTreeWalker(root,NodeFilter.SHOW_TEXT),els=new Set();while(w.nextNode()){const e=w.currentNode.parentElement;if(w.currentNode.textContent.trim()&&!e.closest('svg'))els.add(e)}const targets=[...els],sizes=targets.map(e=>parseFloat(getComputedStyle(e).fontSize));targets.forEach((e,i)=>{e.dataset.d12TextSize=sizes[i];e.style.setProperty('font-size',(sizes[i]*2)+'px','important')});return sizes}""")
   assert enlarged
   p.wait_for_function("count=>{const es=[...document.querySelectorAll('.more-grid [data-d12-text-size]')];return es.length===count&&es.every(e=>Math.abs(parseFloat(getComputedStyle(e).fontSize)-Number(e.dataset.d12TextSize)*2)<.1)}",arg=len(enlarged))
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1');shot('more-text-200-percent')
  assert not errors,errors
  results.append({'touch':touch,'width':width,'screenshots':True,'pageErrors':errors})
  c.close()
 browser.close()
(OUT/'results.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
print('PASS D.1.2',PHASE,flush=True)
