"""Exact source -> lookup -> real DOM/option/a11y checks, including repeated switches."""
import json, os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')));OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
cases=[];evidence=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];confirmations=[];page.on('dialog',lambda d:(confirmations.append(d.message),d.accept()));page.on('pageerror',lambda e:errors.append(str(e)));page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');languages=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(x=>x.code)")
 for route in ['/','/signin','/app/backups','/app/settings','/app/help','/app/legal/terms','/app/clients','/app/catalog','/app/recurring']:
  for width in [390,1440]:
   page.evaluate('(r)=>location.hash="#"+r',route);page.wait_for_timeout(120);page.set_viewport_size({'width':width,'height':1000});reveal_control(page.locator('[data-interface-language]')).select_option('en');page.wait_for_timeout(60)
   counts=page.evaluate("""async()=>{const {TRANSLATION_SOURCE_KEYS:keys}=await import('./src/i18n.js'),known=new Set(keys),nodes=[],attrs=[];const walk=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);while(walk.nextNode()){const n=walk.currentNode,p=n.parentElement,key=n.nodeValue.trim();if(p&&!p.closest('[data-no-i18n],[data-document-content],input,textarea,select,[contenteditable=true]')&&known.has(key)&&!key.includes('{'))nodes.push({node:n,key})}for(const e of document.querySelectorAll('body *'))if(!e.closest('[data-no-i18n],[data-document-content]'))for(const attr of ['aria-label','title','placeholder']){const key=e.getAttribute(attr);if(known.has(key)&&!key.includes('{'))attrs.push({node:e,key,attr})}window.__exact={nodes,attrs};return {texts:nodes.length,attributes:attrs.length}}""")
   for language in languages+['fi','sv','et','en','fi','en']:
    reveal_control(page.locator('[data-interface-language]')).select_option(language);page.wait_for_timeout(35)
    result=page.evaluate("""async language=>{const {t}=await import('./src/i18n.js');let checked=0;const bad=[];for(const {node,key} of window.__exact.nodes)if(node.isConnected){const actual=node.nodeValue.trim(),expected=t(key,language);checked++;if(actual!==expected)bad.push({kind:'text',key,actual,expected,html:node.parentElement.outerHTML,before:getComputedStyle(node.parentElement,'::before').content,after:getComputedStyle(node.parentElement,'::after').content,transform:getComputedStyle(node.parentElement).textTransform})}for(const {node,key,attr} of window.__exact.attrs)if(node.isConnected){checked++;const actual=node.getAttribute(attr),expected=t(key,language);if(actual!==expected)bad.push({kind:attr,key,actual,expected})}for(const node of document.querySelectorAll('[data-i18n-option]')){checked++;const actual=node.textContent,expected=(node.dataset.i18nOptionPrefix||'')+t(node.dataset.i18nOption,language)+(node.dataset.i18nOptionSuffix||'');if(actual!==expected)bad.push({kind:'option',key:node.dataset.i18nOption,actual,expected})}return {checked,bad}}""",language)
    if result['bad']:(OUT/'exact-rendering-failure.json').write_text(json.dumps({'route':route,'width':width,'locale':language,**result},ensure_ascii=False,indent=2),encoding='utf-8')
    assert not result['bad'],(route,width,language,result['bad']);cases.append({'route':route,'width':width,'locale':language,'checks':result['checked']})
   if route=='/app/backups':
    reveal_control(page.locator('[data-interface-language]')).select_option('fi');evidence.append(page.evaluate("""async()=>{const {t}=await import('./src/i18n.js'),node=document.querySelector('[data-form="backup-export"]').closest('section').querySelector('h2'),key='Export an encrypted backup';return {source:key,lookup:t(key,'fi'),textContent:node.textContent,innerText:node.innerText,html:node.outerHTML,before:getComputedStyle(node,'::before').content,after:getComputedStyle(node,'::after').content,transform:getComputedStyle(node).textTransform}}"""))
    page.locator('.backup-grid section').first.screenshot(path=str(OUT/('after-backup-prefix-fi-'+str(width)+'.png')))
    reveal_control(page.locator('[data-interface-language]')).select_option('en')
 # Open financial dialogs in Latvian, then switch without recreating the modal.
 # Explicit source bindings must survive punctuation and adjacent financial data.
 page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),db=await import('./src/db.js'),w=f.c2Fixture();await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}")
 page.reload(wait_until='networkidle');dialog_cases=[]
 for action,form,field,value in [('open-payment','invoice-payment','note','Keep payment note'),('create-credit-note','create-credit-note','reason','Keep correction reason'),('create-payment-reminder','payment-reminder','message','Keep reminder message'),('reverse-payment','payment-reversal','reason','Keep reversal reason')]:
  page.evaluate("location.hash='#/app/doc/invoice-issued'");page.wait_for_timeout(150);reveal_control(page.locator('[data-interface-language]')).select_option('lv');reveal_control(page.locator('[data-action="'+action+'"]').first).click();modal=page.locator('[data-form="'+form+'"]');reveal_control(modal.locator('[name="'+field+'"]')).fill(value)
  before=page.evaluate("async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))")
  for language in languages+['fi','en','lv','en']:
   reveal_control(page.locator('[data-interface-language]')).select_option(language);page.wait_for_timeout(35)
   bad=modal.evaluate("""async(e,lang)=>{const {t}=await import('./src/i18n.js');return [...e.querySelectorAll('[data-i18n-key]')].map(n=>({key:n.dataset.i18nKey,actual:n.textContent,expected:t(n.dataset.i18nKey,lang)})).filter(x=>x.actual!==x.expected)}""",language)
   assert not bad,(form,language,bad);assert modal.locator('[name="'+field+'"]').input_value()==value
  assert page.evaluate("async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))")==before
  dialog_cases.append({'form':form,'initialLocale':'lv','switches':len(languages)+4,'unsavedFieldPreserved':True,'persistedWorkspaceUnchanged':True});reveal_control(page.locator('[data-action="close-modal"]')).click();modal.wait_for(state='detached');assert confirmations[-1]=='Leave this page with unsaved changes?'
 assert not errors,errors;browser.close()
(OUT/'exact-rendering.json').write_text(json.dumps({'cases':cases,'totalChecks':sum(c['checks'] for c in cases),'financialDialogSwitching':dialog_cases,'explicitDiscardConfirmations':confirmations,'sourceLookupDom':evidence,'pageErrors':errors,'physicalDevice':False},ensure_ascii=False,indent=2),encoding='utf-8')
print('PASS exact source/lookup/DOM:',len(cases),'locale/state/width visits;',sum(c['checks'] for c in cases),'text, attribute and option comparisons')
