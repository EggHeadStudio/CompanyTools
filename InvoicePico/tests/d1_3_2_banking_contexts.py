"""Actual country/profile controls, OCR 1–4, saved references and safe restore."""
import json
import fitz
from d1_3_2_browser_support import OUT,WIDTHS,READ,lang,go,install,expand,geometry,SWITCHES
from ux_controls import reveal_control

def banking_contexts(browser):
 results=[]
 for locale in ['et','sv']:
  context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True);page=context.new_page();page.on('dialog',lambda d:d.accept());install(page);lang(page,locale)
  go(page,'/app/doc/draft','.editor-form')
  reveal_control(page.locator('[data-client-field="name"]')).fill('Åä Synthetic Bank Customer');reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Öö banking reference');reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('100');reveal_control(page.locator('#document-language')).select_option(locale)
  profiles=[]
  for profile,schemes in [('FI',['none','fiDomestic','iso11649','unstructured']),('EE',['none','eeDomestic','iso11649','unstructured']),('OTHER',['none','unstructured','iso11649'])]:
   reveal_control(page.locator('[data-payment-profile-field]')).select_option(profile)
   actual=page.locator('[data-payment-reference-field="scheme"] option').evaluate_all('es=>es.filter(e=>!e.disabled).map(e=>e.value)');assert actual==schemes,(locale,profile,actual)
   profiles.append({'profile':profile,'actualEnabledSchemes':actual,'labels':page.locator('[data-payment-reference-field="scheme"] option').all_text_contents()})
  modes=[]
  labels=['OCR 1 — Leebe kontrolljärgu kontroll','OCR 2 — Kontrolljärgu range kontroll','OCR 3 — Muutuva pikkuse kontroll','OCR 4 — Fikseeritud pikkuse kontroll'] if locale=='et' else ['OCR 1 — Mjuk kontroll av checksiffra','OCR 2 — Hård kontroll av checksiffra','OCR 3 — Hård kontroll med variabel längd','OCR 4 — Hård kontroll med fast längd']
  for mode in ['ocr1','ocr2','ocr3','ocr4']:
   print('BANKING',locale,mode,flush=True)
   go(page,'/app/settings','#settings-form');expand(page)
   for name,value in [('country','Sweden'),('currency','SEK'),('paymentProfileCountry','SE'),('swedishOcrMode',mode)]:reveal_control(page.locator(f'[name="{name}"]')).select_option(value)
   reveal_control(page.locator('[name="bankgiro"]')).fill('1234567');reveal_control(page.locator('[name="swedishOcrLengths"]')).fill('12, 14')
   assert page.locator('[name="swedishOcrMode"] option').all_text_contents()[1:]==labels
   for width in WIDTHS:
    page.set_viewport_size({'width':width,'height':1000});geometry(page)
   page.set_viewport_size({'width':1440,'height':1000});reveal_control(page.locator('#settings-form button[type="submit"]')).click();page.wait_for_timeout(120)
   go(page,'/app/doc/draft','.editor-form');reveal_control(page.locator('[data-doc-field="currency"]')).select_option('SEK');reveal_control(page.locator('[data-payment-profile-field]')).select_option('SE');reveal_control(page.locator('[data-se-ocr-mode]')).select_option(mode);reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('seOcr')
   old_reference=page.locator('[data-payment-reference-field="value"]').input_value();reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
   field=page.locator('[data-payment-reference-field="value"]');page.wait_for_function("old=>{const e=document.querySelector('[data-payment-reference-field=value]');return e?.value!==old&&e?.getAttribute('aria-invalid')==='false'}",arg=old_reference);page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0");reference=field.input_value();assert reference.isdigit()
   if mode=='ocr3':assert reference[-2]==str(len(reference)%10)
   if mode=='ocr4':assert len(reference) in [12,14]
   before=page.evaluate(READ)
   for language in SWITCHES:
    lang(page,language);assert field.input_value()==reference;assert page.evaluate(READ)==before
   lang(page,locale)
   if mode=='ocr2':
    reveal_control(field).fill('12345683');page.wait_for_function("document.querySelector('[data-payment-reference-field=value]')?.getAttribute('aria-invalid')==='true'")
    expected='Kontrolljärk on vale.' if locale=='et' else 'Kontrollsiffran är felaktig.';assert expected in page.locator('#payment-reference-status').inner_text();reveal_control(field).fill(reference)
   page.reload(wait_until='networkidle');page.wait_for_selector('.editor-form');assert page.locator('[data-payment-reference-field="value"]').input_value()==reference
   # Finnish national barcode remains unavailable in Swedish SEK profile.
   expand(page);text=page.locator('body').inner_text();expected='Soome pangavöötkood' if locale=='et' else 'Finsk bankstreckkod';assert expected in text,(locale,text)
   modes.append({'mode':mode,'reference':reference,'reloadRetained':True,'languageSwitches':len(SWITCHES),'correctNationalEligibilityExplanation':True})
  with page.expect_download() as downloaded:reveal_control(page.locator('[data-action="download-pdf"]').last).click()
  pdfdata=downloaded.value.path().read_bytes();pdf=fitz.open(stream=pdfdata,filetype='pdf');pdftext=' '.join(p.get_text() for p in pdf);assert reference in pdftext.replace(' ','');assert ('Bankgiro number' if locale=='et' else 'Bankgironummer') in pdftext,(locale,pdftext);(OUT/f'banking-{locale}.pdf').write_bytes(pdfdata);pdf[0].get_pixmap().save(str(OUT/f'banking-{locale}.png'))
  before=page.evaluate(READ);reference=next(d for d in before['documents'] if d['id']=='draft')['paymentReference'];encoded=page.evaluate("async()=>{const b=await import('./src/backup.js'),db=await import('./src/db.js');return b.encryptBackup(await db.readWorkspace(localStorage.getItem('invoicepico_active')),'D132 banking restore synthetic only')}")
  go(page,'/app/backups','[data-form="backup-import"]');reveal_control(page.locator('#backup-file')).set_input_files({'name':'d132-bank.ipbackup','mimeType':'application/json','buffer':encoded.encode()});reveal_control(page.locator('#backup-import-password')).fill('D132 banking restore synthetic only');reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click();page.wait_for_selector('[data-action="confirm-backup-restore"]')
  for language in SWITCHES:
   lang(page,language);assert page.evaluate(READ)==before;assert page.locator('[data-backup-review]').is_visible()
  if page.locator('#backup-review-ack').count():reveal_control(page.locator('#backup-review-ack')).check()
  reveal_control(page.locator('[data-action="confirm-backup-restore"]')).click();page.wait_for_url('**/#/app/dashboard');restored=page.evaluate(READ);assert restored['id']!=before['id'];assert restored['documents']==before['documents'];assert restored['settings']==before['settings'];assert next(d for d in restored['documents'] if d['id']=='draft')['paymentReference']==reference
  go(page,'/app/doc/draft','.editor-form');assert page.locator('[data-payment-reference-field="value"]').input_value()==reference['value']
  page.screenshot(path=str(OUT/f'banking-{locale}-1440.png'));results.append({'locale':locale,'profiles':profiles,'modes':modes,'actualEncryptedV2RestoreRetainsAllDocumentsAndBankSettings':True});context.close()
 (OUT/'et-sv-banking-contexts.json').write_text(json.dumps({'result':'PASS','contexts':results},ensure_ascii=False,indent=2),encoding='utf-8')
 print('PASS ET/SV actual profile choices, OCR 1–4, warnings, reload, language switching and encrypted restore',flush=True)
