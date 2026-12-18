"""Exploratory real-browser capture; isolated synthetic workspace only."""
import json, os, re
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'docs/evidence/d1_1';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
CAPTURE="""() => [...document.querySelectorAll('a,button,input,select,textarea,summary,[role=button]')].filter(e=>e.getClientRects().length).map(e=>({tag:e.tagName,type:e.type,id:e.id,name:e.name,action:e.dataset.action||'',href:e.getAttribute('href'),label:e.getAttribute('aria-label')||e.innerText||e.closest('label')?.innerText||e.previousElementSibling?.innerText||'',disabled:e.disabled||false,data:{...e.dataset},form:e.closest('form')?.dataset.form,options:e.tagName==='SELECT'?[...e.options].map(o=>({value:o.value,text:o.text})):undefined}))"""
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE,wait_until='networkidle');page.locator('[data-interface-language]').first.select_option('en')
 routes=['/','/home','/signin','/withdrawal','/privacy','/legal']+['/legal/'+s for s in ['terms','privacy','data-backups','billing','consumer-rights','cookies-storage','responsible-computing','company']]
 inventory={};pilot={};exact=[]
 def capture(route):
  page.evaluate('(r)=>location.hash="#"+r',route);page.wait_for_timeout(120)
  inventory[route]=page.evaluate(CAPTURE)
 for route in routes:capture(route)
 page.evaluate("location.hash='#/signin'");page.locator('[data-action="open-demo"][data-plan="entrepreneur"]').click();page.wait_for_url('**/#/app/dashboard')
 for route in ['/app/dashboard','/app/documents','/app/recurring','/app/clients','/app/catalog','/app/scan','/app/backups','/app/settings','/app/billing','/app/help','/app/legal']+['/app/legal/'+s for s in ['terms','privacy','data-backups','billing','consumer-rights','cookies-storage','responsible-computing','company']]:capture(route)
 for kind in ['invoice','quote','receipt','credit','payslip']:
  page.evaluate("location.hash='#/app/documents'");page.locator(f'[data-action="new-doc"][data-kind="{kind}"]').first.click();page.wait_for_function("location.hash.startsWith('#/app/doc/')");page.wait_for_timeout(200);inventory['/app/doc/'+kind]=page.evaluate(CAPTURE)
 for route in ['/','/signin','/app/dashboard','/app/documents','/app/clients','/app/catalog','/app/recurring','/app/settings','/app/backups','/app/billing','/app/help','/app/scan']:
  page.evaluate('(r)=>location.hash="#"+r',route);page.wait_for_timeout(120)
  for language in ['en','fi','et','sv','de','el','uk','en','fi','sv','en']:
   page.locator('[data-interface-language]').first.select_option(language);page.wait_for_timeout(60)
   pilot[route+'|'+language]=page.locator('body').inner_text()
   # Compare every explicitly sourced label and attribute to the shipped lookup.
   result=page.evaluate("""async lang=>{const {t}=await import('./src/i18n.js');return [...document.querySelectorAll('[data-i18n-key]')].filter(e=>e.getClientRects().length).map(e=>({key:e.dataset.i18nKey,actual:e.textContent,expected:t(e.dataset.i18nKey,lang,Object.fromEntries([...Object.entries(e.dataset).filter(([k])=>k.startsWith('i18nParam')&&!k.endsWith('Key')).map(([k,v])=>[k.slice(9,10).toLowerCase()+k.slice(10),e.dataset[k+'Key']?t(e.dataset[k+'Key'],lang):v]),...(e.dataset.i18nCount===undefined?[]:[['count',e.dataset.i18nCount]])])),before:getComputedStyle(e,'::before').content,after:getComputedStyle(e,'::after').content,transform:getComputedStyle(e).textTransform})).filter(e=>e.actual!==e.expected)}""",language)
   exact.extend([{'route':route,'locale':language,**x} for x in result])
  if route in ['/','/signin','/app/dashboard','/app/documents','/app/settings','/app/backups','/app/billing']:
   for width,language in [(1440,'en'),(390,'fi')]:
    page.set_viewport_size({'width':width,'height':900});page.locator('[data-interface-language]').first.select_option(language);page.wait_for_timeout(150);page.screenshot(path=str(OUT/('before-'+route.strip('/').replace('/','-')+'-'+str(width)+'.png')),full_page=True)
   page.set_viewport_size({'width':1440,'height':1000});page.locator('[data-interface-language]').first.select_option('en')
 (OUT/'probe-controls.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2),encoding='utf-8')
 (OUT/'pilot-rendered-text.json').write_text(json.dumps(pilot,ensure_ascii=False,indent=2),encoding='utf-8')
 (OUT/'probe-exact-labels.json').write_text(json.dumps({'mismatches':exact,'pageErrors':errors,'engine':browser.version},ensure_ascii=False,indent=2),encoding='utf-8')
 print(json.dumps({'routes':len(inventory),'controls':sum(map(len,inventory.values())),'explicitLabelMismatches':exact,'errors':errors},ensure_ascii=False))
 browser.close()
