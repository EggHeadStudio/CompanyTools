"""Additional final-source public sections and paid-state light/dark screenshots."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2];sys.path.insert(0,str(APP/'tests'))
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import BASE,OUT,lang,go,READ
from ux_controls import reveal_control
shots=[];cases=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 for locale in ['en','fi']:
  context=browser.new_context(viewport={'width':768,'height':1000},reduced_motion='reduce');page=context.new_page();page.goto(BASE,wait_until='networkidle');lang(page,locale)
  for width in [375,768,1440]:
   page.set_viewport_size({'width':width,'height':1000})
   for selector,name in [('.lightweight-section','storage-cards'),('.pricing-grid','demo-cards')]:
    target=page.locator(selector);target.wait_for();file=f'final-{name}-{locale}-{width}.png';target.screenshot(path=str(OUT/file));shots.append(file)
  go(page,'/signin','main h1');file=f'final-demo-entry-{locale}.png';page.screenshot(path=str(OUT/file),full_page=True);shots.append(file);context.close()
 for locale in ['en','fi']:
  for theme in ['light','dark']:
   context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();page.goto(BASE,wait_until='networkidle')
   page.evaluate("""async theme=>{const f=await import('./tests/invoice_payment_status_fixture.mjs'),db=await import('./src/db.js'),w=f.paymentStatusFixture('entrepreneur','paid');w.settings.appearance=theme;await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/documents'}""",theme)
   page.reload(wait_until='networkidle');page.wait_for_selector('#documents-results');lang(page,locale);before=page.evaluate(READ)
   assert page.locator('.app-shell').get_attribute('data-theme')==theme
   for width in [390,1440]:
    page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(70)
    for route,selector in [('/app/documents','#documents-results'),('/app/doc/invoice','.editor-form')]:
     go(page,route,selector);badges=page.locator('[data-effective-status-key="Paid"]:visible');assert badges.count()
     assert all(b.inner_text()==('Maksettu' if locale=='fi' else 'Paid') for b in badges.all())
     for badge in badges.all():
      colour=badge.evaluate('e=>getComputedStyle(e).color');parts=[int(x) for x in colour.removeprefix('rgb(').removesuffix(')').split(',')];assert parts[1]>parts[0] and parts[1]>parts[2],colour
     if route.endswith('invoice'):assert page.locator('[data-invoice-status-select] option').evaluate_all('es=>es.map(e=>e.value)')==['draft','sent','cancelled'];assert page.locator('[data-invoice-status-select]').input_value()=='sent'
     file=f'final-paid-{locale}-{theme}-{route.split("/")[-1]}-{width}.png';page.screenshot(path=str(OUT/file));shots.append(file);cases.append({'locale':locale,'theme':theme,'width':width,'route':route,'greenPaid':True})
     assert page.evaluate(READ)==before
   context.close()
 browser.close()
(OUT/'additional-visual-capture.json').write_text(json.dumps({'screenshots':shots,'paidCases':cases,'physicalDevice':False},ensure_ascii=False,indent=2),encoding='utf-8');print('Captured final public sections and',len(cases),'green Paid light/dark views')
