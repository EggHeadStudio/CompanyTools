"""Independent reviewed ET/SV expectations in real public, tier and financial UI."""
import json
from playwright.sync_api import sync_playwright
from d1_3_2_browser_support import OUT,WIDTHS,lang,go,install,expand,geometry
from ux_controls import reveal_control
from d1_3_2_banking_contexts import banking_contexts
results=[];shots=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 for tier in ['simple','advanced','entrepreneur']:
  context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());install(page,tier)
  for locale in ['et','sv']:
   lang(page,locale)
   for route,selector,pair in [
    ('/','.landing h1',[['Andmed salvestatakse vaikimisi seadmesse','Taganemisõigus ja tellimuse lõpetamine'],['Data lagras lokalt som standard','Ångerrätt och uppsägning']]),
    ('/signin','main h1',[['Tere tulemast InvoicePicosse.'],['Välkommen till InvoicePico.']]),
    ('/app/dashboard','main h1',[['Registreeritud maksete ülevaade','Kliendid'],['Översikt över registrerade betalningar','Kunder']]),
    ('/app/documents','main h1',[['Dokumendid'],['Dokument']]),
    ('/app/clients','main h1',[['Kliendid'],['Kunder']]),
    ('/app/settings','#settings-form',[['Dokumentide vaikekeel'],['Standardspråk för dokument']]),
    ('/app/backups','main h1',[['Ekspordi krüptitud varukoopia'],['Exportera en krypterad säkerhetskopia']]),
    ('/app/billing','main h1',[['Praegune demopakett:'],['Aktuellt demopaket:']]),
    ('/app/help','main h1',[[],[]]),('/app/scan','main h1',[[],[]]),('/app/more','main h1',[[],[]]),
    ('/app/doc/invoice-issued','.editor-form',[['Maksete jälgimine'],['Betalningsuppföljning']])]:
    words=pair[0 if locale=='et' else 1]
    go(page,route,selector)
    if route=='/signin':
     expected_cards=['Lihtne · testtööruum','Täiustatud · testtööruum','Ettevõtja · testtööruum'] if locale=='et' else ['Enkel · testarbetsyta','Avancerad · testarbetsyta','Företagare · testarbetsyta']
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
   for action,form,expected in [('open-payment','invoice-payment','Saadud summa' if locale=='et' else 'Mottaget belopp'),('create-credit-note','create-credit-note','Krediteeritav kogus' if locale=='et' else 'Antal att kreditera'),('reverse-payment','payment-reversal','Tühista maksekirje' if locale=='et' else 'Återför betalningspost')]:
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
  assert not errors,errors;context.close();print('PASS independent ET/SV UI',tier,flush=True)
 banking_contexts(browser)
 browser.close()
(OUT/'et-sv-linguistic-ui.json').write_text(json.dumps({'result':'PASS','visits':len(results),'cases':results,'screenshots':shots,'physicalDevice':False,'browser':'Chromium emulated widths'},ensure_ascii=False,indent=2),encoding='utf-8')
