"""Independent reviewed EN/FI expectations in real public, tier and financial UI."""
import json
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import OUT,WIDTHS,lang,go,install,expand,geometry
from ux_controls import reveal_control
results=[];shots=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 for tier in ['simple','advanced','entrepreneur']:
  context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());install(page,tier)
  for locale in ['en','fi']:
   lang(page,locale)
   for route,selector,words in [
    ('/','.landing h1',['Local-first storage','Demo plans'] if locale=='en' else ['Paikallinen tallennus','Demotasot','Peruuttaminen ja irtisanominen']),
    ('/signin','main h1',['Welcome to InvoicePico.'] if locale=='en' else ['Tervetuloa InvoicePicoon.']),
    ('/app/dashboard','main h1',['Recorded payments overview','Customers'] if locale=='en' else ['Kirjattujen maksujen yhteenveto','Asiakkaat']),
    ('/app/documents','main h1',['Documents'] if locale=='en' else ['Asiakirjat']),
    ('/app/clients','main h1',['Customers'] if locale=='en' else ['Asiakkaat']),
    ('/app/settings','#settings-form',(['Workspace accent colour'] if tier=='entrepreneur' else [])+['Default document language'] if locale=='en' else (['Työtilan korostusväri'] if tier=='entrepreneur' else [])+['Asiakirjojen oletuskieli']),
    ('/app/backups','main h1',['Export an encrypted backup'] if locale=='en' else ['Vie salattu varmuuskopio']),
    ('/app/billing','main h1',['Current demo plan:','No subscription trial'] if locale=='en' else ['Nykyinen demotaso:','Tilausten kokeilujaksoa']),
    ('/app/help','main h1',[]),('/app/scan','main h1',[]),('/app/more','main h1',[]),
    ('/app/doc/invoice-issued','.editor-form',['Payment tracking'] if locale=='en' else ['Maksujen seuranta'])]:
    go(page,route,selector)
    if route=='/signin':
     expected_cards=['Simple · test workspace','Advanced · test workspace','Entrepreneur · test workspace'] if locale=='en' else ['Perus · testityötila','Laaja · testityötila','Yrittäjä · testityötila']
     assert page.locator('.demo-cards .demo-card strong').all_inner_texts()==expected_cards,(locale,'contextual demo captions')
    if route=='/app/settings':
     expand(page);assert page.locator('#workspaceAccent').count()==(1 if tier=='entrepreneur' else 0)
    for word in words:assert word in page.locator('body').inner_text(),(tier,locale,route,word)
    for width in WIDTHS:
     page.set_viewport_size({'width':width,'height':1000});page.wait_for_timeout(35);geometry(page)
     results.append({'tier':tier,'locale':locale,'route':route,'width':width,'independentExpected':words})
     if tier=='entrepreneur' and width in [390,1440]:
      name=f'linguistic-{locale}-{route.strip("/").replace("/","-") or "landing"}-{width}.png';page.screenshot(path=str(OUT/name));shots.append(name)
    page.set_viewport_size({'width':1440,'height':1000})
   # Literal important labels inside real dynamic dialogs, not dictionary-derived expectations.
   go(page,'/app/doc/invoice-issued','.editor-form')
   for action,form,expected in [('open-payment','invoice-payment','Received amount' if locale=='en' else 'Vastaanotettu summa'),('create-credit-note','create-credit-note','Quantity to credit' if locale=='en' else 'Hyvitettävä määrä'),('reverse-payment','payment-reversal','Reverse recorded payment' if locale=='en' else 'Kumoa maksukirjaus')]:
    reveal_control(page.locator(f'[data-action="{action}"]').first).click();modal=page.locator(f'[data-form="{form}"]');modal.wait_for();assert expected in modal.inner_text()+' '+page.locator('#modal-root').inner_text()+' '+' '.join(modal.locator('[aria-label]').evaluate_all('es=>es.map(e=>e.getAttribute("aria-label"))')),(locale,form,expected)
    for width in WIDTHS:
     page.set_viewport_size({'width':width,'height':1000});geometry(page)
     if tier=='entrepreneur' and width in [390,1440]:
      name=f'linguistic-{locale}-{form}-{width}.png';page.screenshot(path=str(OUT/name));shots.append(name)
    if tier=='entrepreneur':
     name=f'linguistic-{locale}-{form}-1920.png';page.screenshot(path=str(OUT/name));shots.append(name)
    reveal_control(page.locator('[data-action="close-modal"]')).click();modal.wait_for(state='detached');page.set_viewport_size({'width':1440,'height':1000})
   go(page,'/app/recurring','main h1');reveal_control(page.locator('[data-action="new-recurring-template"]')).click();page.wait_for_selector('[data-form="recurring-template"]')
   for width in WIDTHS:
    page.set_viewport_size({'width':width,'height':1000});geometry(page)
    if tier=='entrepreneur' and width in [390,1440]:
     name=f'linguistic-{locale}-recurring-template-{width}.png';page.screenshot(path=str(OUT/name));shots.append(name)
   reveal_control(page.locator('[data-action="close-modal"]').first).click();page.set_viewport_size({'width':1440,'height':1000})
  assert not errors,errors;context.close();print('PASS independent EN/FI UI',tier,flush=True)
 browser.close()
(OUT/'linguistic-ui.json').write_text(json.dumps({'result':'PASS','visits':len(results),'cases':results,'screenshots':shots,'physicalDevice':False,'browser':'Chromium emulated widths'},ensure_ascii=False,indent=2),encoding='utf-8')
