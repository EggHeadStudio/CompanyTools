"""Native-module browser control inventory and concrete print/dialog regressions."""
import base64, json, os
import fitz
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')));OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
WIDTHS=[320,375,390,430,768,1024,1440,1920]
SLUGS=['terms','privacy','data-backups','billing','consumer-rights','cookies-storage','responsible-computing','company']
CAPTURE=r"""() => [...document.querySelectorAll('a,button,input,select,textarea,summary,canvas,[role=button]')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,type:e.getAttribute('type')||'',id:e.id,name:e.name||'',action:e.dataset.action||'',href:e.getAttribute('href'),label:e.getAttribute('aria-label')||e.getAttribute('aria-labelledby')?.split(/\s+/).map(id=>document.getElementById(id)?.textContent||'').join(' ')||e.labels?.[0]?.innerText||e.innerText?.trim()||e.title||e.previousElementSibling?.innerText||'',title:e.title,disabled:!!e.disabled,hidden:!!e.hidden,data:{...e.dataset},form:e.closest('form')?.dataset.form||'',dialog:!!e.closest('[role=dialog]'),options:e.tagName==='SELECT'?[...e.options].map(o=>({value:o.value,text:o.text})):undefined}))"""
inventory=[];checks=[];geometries=[];accessibility=[];engine=None
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True);engine=browser.version
 for plan in ['simple','advanced','entrepreneur']:
  context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en')
  page.evaluate("async plan=>{const f=await import('./tests/c2_fixture.mjs'),d=await import('./src/db.js'),w=f.c2Fixture(plan);await d.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}",plan);page.reload(wait_until='networkidle')
  def go(route):page.evaluate('(r)=>location.hash="#"+r',route);page.wait_for_timeout(120)
  def capture(state):
   for width in [1440,390]:
    page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(80)
    inventory.append({'tier':plan,'state':state,'width':width,'hash':page.evaluate('location.hash'),'controls':page.evaluate(CAPTURE)})
   page.set_viewport_size({'width':1440,'height':1000})
  routes=['/','/home','/signin','/withdrawal','/privacy','/legal']+['/legal/'+s for s in SLUGS]+['/app/dashboard','/app/documents','/app/recurring','/app/recurring/recurring','/app/clients','/app/catalog','/app/scan','/app/backups','/app/settings','/app/billing','/app/help','/app/legal']+['/app/legal/'+s for s in SLUGS]
  for route in routes:go(route);capture(route)
  for kind in ['invoice','quote','receipt','credit','payslip']:
   go('/app/documents');button=page.locator(f'[data-action="new-doc"][data-kind="{kind}"]').first
   if not button.count() or (kind=='payslip' and plan!='entrepreneur'):checks.append({'tier':plan,'kind':kind,'result':'NOT AVAILABLE','reason':'Existing plan definition excludes this kind'});continue
   reveal_control(button).click();page.wait_for_function("location.hash.startsWith('#/app/doc/')");page.wait_for_selector('.editor-form');capture('/app/doc/'+kind)
  for state,route,action in [('client','/app/clients','open-client'),('item','/app/catalog','open-item'),('recurring-template','/app/recurring','new-recurring-template'),('invoice-payment','/app/doc/invoice-issued','open-payment'),('create-credit-note','/app/doc/invoice-issued','create-credit-note'),('payment-reminder','/app/doc/invoice-issued','create-payment-reminder'),('payment-reversal','/app/doc/invoice-issued','reverse-payment')]:
   go(route);opener=page.locator(f'[data-action="{action}"]').first;reveal_control(opener).click();page.wait_for_selector('[role="dialog"]');capture(route+'#'+state)
   assert page.locator('[role="dialog"]').get_attribute('aria-labelledby')=='workspace-dialog-title'
   assert page.evaluate("!!document.activeElement.closest('[role=dialog]')")
   targets=page.locator('[role="dialog"] a[href], [role="dialog"] button:not(:disabled),[role="dialog"] input:not([type="hidden"]):not(:disabled),[role="dialog"] select:not(:disabled),[role="dialog"] textarea:not(:disabled)')
   for _ in range(targets.count()+2):page.keyboard.press('Tab');assert page.evaluate("!!document.activeElement.closest('[role=dialog]')"),(plan,state,'Tab escaped')
   for _ in range(targets.count()+2):page.keyboard.press('Shift+Tab');assert page.evaluate("!!document.activeElement.closest('[role=dialog]')"),(plan,state,'Shift+Tab escaped')
   if plan=='entrepreneur':page.screenshot(path=str(OUT/('after-dialog-'+state+'.png')),full_page=True)
   page.keyboard.press('Escape');assert not page.locator('[role="dialog"]').count();assert page.evaluate('(action)=>document.activeElement.dataset.action===action',action)
   checks.append({'tier':plan,'dialog':state,'tabCycleBothDirections':True,'accessibleTitle':True,'escape':True,'returnFocus':True})
  go('/app/doc/invoice-issued');popups=[];popup_requests=[]
  def popup_opened(popup):
   popups.append(popup);popup.on('request',lambda r:popup_requests.append(r.url))
  page.on('popup',popup_opened)
  page.evaluate("""()=>{const actual=URL.createObjectURL.bind(URL);URL.createObjectURL=blob=>{const url=actual(blob);if(blob.type==='application/pdf')window.__printedPdf={blob,url};return url}}""")
  with page.expect_popup() as popup:reveal_control(page.locator('[data-action="print-doc"]')).click()
  preview=popup.value;assert preview.evaluate('window.opener===null')
  page.wait_for_function('window.__printedPdf?.blob.size>0');page.wait_for_timeout(150)
  printed=page.evaluate("""async()=>{const {blob,url}=window.__printedPdf,bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));return {url,pdf:btoa(binary)}}""")
  assert printed['url'] in popup_requests,(plan,popup_requests,printed['url'])
  pdf=fitz.open(stream=base64.b64decode(printed['pdf']),filetype='pdf');assert 'INV-C2-1' in ''.join(p.get_text() for p in pdf)
  assert not any('Pop-up blocked' in t for t in page.locator('.toast').all_inner_texts())
  if not preview.is_closed():preview.close()
  page.evaluate('window.__actualOpen=window.open;window.open=()=>null');reveal_control(page.locator('[data-action="print-doc"]')).click();page.wait_for_function("[...document.querySelectorAll('.toast')].some(e=>e.textContent.includes('Pop-up blocked'))");assert len(popups)==1;page.evaluate('window.open=window.__actualOpen');checks.append({'tier':plan,'printActualBlobPopup':True,'openerIsNull':True,'noFalseBlockedMessage':True,'actualBlockedMessage':True})
  for route in ['/app/settings','/app/doc/draft','/app/doc/invoice-issued','/app/documents','/app/backups','/app/recurring']:
   go(route)
   for width in WIDTHS:
    page.set_viewport_size({'width':width,'height':900});page.evaluate('()=>document.fonts.ready');page.wait_for_timeout(120)
    sizes=page.evaluate("""()=>({width:innerWidth,scroll:document.documentElement.scrollWidth,badFields:[...document.querySelectorAll('.panel input,.panel select,.panel textarea')].filter(e=>e.getClientRects().length).map(e=>{const a=e.getBoundingClientRect(),b=e.closest('.panel').getBoundingClientRect();return {id:e.id,name:e.name,left:a.left,right:a.right,panelLeft:b.left,panelRight:b.right}}).filter(x=>x.left<x.panelLeft-1||x.right>x.panelRight+1)})""")
    assert sizes['scroll']<=width+1,(plan,route,width,sizes);assert not sizes['badFields'],(plan,route,width,sizes)
    geometries.append({'tier':plan,'route':route,'width':width,'containedFields':True,'noHorizontalOverflow':True})
   if plan=='entrepreneur':
    for locale,width in [('en',1440),('fi',390),('et',768),('sv',390),('de',1024),('el',320),('uk',430)]:
     page.set_viewport_size({'width':width,'height':900});reveal_control(page.locator('[data-interface-language]')).select_option(locale);page.wait_for_timeout(180);page.screenshot(path=str(OUT/('after-'+route.split('/')[-1]+'-'+locale+'-'+str(width)+'.png')),full_page=True)
    reveal_control(page.locator('[data-interface-language]')).select_option('en')
  go('/app/settings');page.set_viewport_size({'width':1440,'height':1000});page.keyboard.press('Tab');accessibility.append({'tier':plan,'unassociatedFields':page.evaluate("()=>[...document.querySelectorAll('main input:not([type=hidden]),main select,main textarea')].filter(e=>e.getClientRects().length&&!e.labels?.length&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')).map(e=>({id:e.id,name:e.name,type:e.type}))"),'unnamedButtons':page.evaluate("()=>[...document.querySelectorAll('button')].filter(e=>e.getClientRects().length&&!e.textContent.trim()&&!e.getAttribute('aria-label')&&!e.title).map(e=>e.outerHTML)"),'statusRoles':page.locator('[role=status]').count(),'reducedMotion':page.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")})
  assert not accessibility[-1]['unassociatedFields'],accessibility[-1]
  assert not accessibility[-1]['unnamedButtons'],accessibility[-1]
  assert not errors,errors;checks.append({'tier':plan,'pageErrors':errors});context.close();print('PASS inventory, keyboard, print, widths:',plan,flush=True)
 browser.close()
(OUT/'control-inventory-raw.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
(OUT/'product-audit.json').write_text(json.dumps({'engine':engine,'checks':checks,'geometries':geometries,'accessibility':accessibility},ensure_ascii=False,indent=2),encoding='utf-8')
