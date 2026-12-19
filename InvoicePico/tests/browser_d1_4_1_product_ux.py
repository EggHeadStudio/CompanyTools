"""D141 actual controls, exact tier claims, safe defaults, restore and display-only branding."""
import base64,json,os
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import BASE,READ,WIDTHS,lang,go,install,expand
from d1_3_2_browser_support import geometry
from ux_controls import reveal_control
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_D141_OUTPUT',ROOT/'docs/evidence/d1_4_1/final/product-ux'));OUT.mkdir(parents=True,exist_ok=True)
KEYS={
 'en':["Enter the account holder's name, IBAN and BIC supplied by your bank. Account ownership is not verified.",'Payment profile controls available reference types. It does not change language, currency or document layout.',"Invoice number identifies the document; customer reference identifies the buyer's order; payment reference helps match the transfer; bank transaction reference identifies a recorded bank transaction.",'Choose the reference type and payment terms in each document. Workspace payment settings do not rewrite issued documents.'],
 'fi':['Anna pankiltasi saamasi tilinhaltijan nimi, IBAN ja BIC. Tilin omistajuutta ei varmenneta.','Maksuprofiili määrittää käytettävissä olevat viitetyypit. Se ei muuta kieltä, valuuttaa tai asiakirjan asettelua.','Laskun numero yksilöi asiakirjan, asiakasviite ostajan tilauksen. Maksuviite auttaa kohdistamaan tilisiirron, ja pankkitapahtuman viite yksilöi kirjatun pankkitapahtuman.','Valitse viitetyyppi ja maksuehdot kussakin asiakirjassa. Työtilan maksuasetusten muuttaminen ei muuta vahvistettuja asiakirjoja.'],
 'et':['Sisesta pangast saadud kontoomaniku nimi, IBAN ja BIC. Konto omandiõigust ei kontrollita.','Makseprofiil määrab saadaolevad viitetüübid. See ei muuda keelt, valuutat ega dokumendi kujundust.','Arve number tähistab dokumenti, kliendi viide ostja tellimust. Makseviide aitab ülekannet arvega seostada ja pangatehingu viide tähistab registreeritud pangatehingut.','Vali viitetüüp ja maksetingimused igas dokumendis eraldi. Tööruumi makseseadete muutmine ei muuda väljastatud dokumente.'],
 'sv':['Ange kontohavarens namn, IBAN och BIC enligt bankens uppgifter. Kontoägandet verifieras inte.','Betalningsprofilen styr vilka referenstyper som är tillgängliga. Den ändrar inte språk, valuta eller dokumentlayout.','Fakturanumret identifierar dokumentet och kundreferensen köparens beställning. Betalningsreferensen hjälper till att matcha överföringen och banktransaktionens referens identifierar en registrerad banktransaktion.','Välj referenstyp och betalningsvillkor i varje dokument. Arbetsytans betalningsinställningar ändrar inte utfärdade dokument.']}
def open_payment(page):
 section=page.locator('#settings-form [data-ux-section="payment"]');reveal_control(section.locator(':scope > summary')).click() if not section.evaluate('e=>e.open') else None
def save(page):
 reveal_control(page.locator('#settings-form button[type="submit"]')).click();page.wait_for_timeout(300);page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0")
def field(page,name):return reveal_control(page.locator(f'#settings-form [name="{name}"]'))
def pdf_download(page,name):
 with page.expect_download() as downloaded:reveal_control(page.locator('[data-action="download-pdf"]').last).click()
 data=downloaded.value.path().read_bytes();(OUT/(name+'.pdf')).write_bytes(data);pdf=fitz.open(stream=data,filetype='pdf');text=' '.join(p.get_text() for p in pdf);assert pdf[0].rect.width>590 and pdf[0].rect.height>840;pdf[0].get_pixmap().save(str(OUT/(name+'.png')));return text
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True);results={};shots=[]
 # Ordinary setup from the real blank-workspace form, no national agreement UI.
 ctx=browser.new_context(viewport={'width':390,'height':1000},reduced_motion='reduce',accept_downloads=True);page=ctx.new_page();page.goto(BASE,wait_until='networkidle');lang(page,'en');go(page,'/signin','h1');page.locator('[name="workspaceName"]').fill('Ordinary Synthetic Studio');page.locator('[data-form="create-workspace"] button[type="submit"]').click();page.wait_for_selector('.stat-grid');go(page,'/app/settings','#settings-form')
 for name,value in [('address','42 Test Street'),('city','Helsinki'),('postalCode','00100'),('bank','Ordinary Synthetic Studio'),('iban','FI2112345600000785'),('bic','NDEAFIHH')]:field(page,name).fill(value)
 assert not page.locator('[data-ux-section="swedish-agreement"]').evaluate('e=>e.open');save(page)
 go(page,'/app/documents');reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('.editor-form');reveal_control(page.locator('[data-client-field="name"]')).fill('Ordinary synthetic customer');reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Ordinary service');reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('100');text=pdf_download(page,'ordinary-invoice');assert 'Ordinary Synthetic Studio' in text and 'Ordinary synthetic customer' in text;assert 'FI21' in text;assert not page.locator('[data-ux-section="payment"]').evaluate('e=>e.open');results['ordinaryJourney']={'blankWorkspaceRealUi':True,'validSearchablePdfDownloaded':True,'noSpecializedControlsNeeded':True};ctx.close();print('D141 ordinary invoice PASS',flush=True)
 # Three real tiers: baseline feature gates and one shared card/selector contract.
 tiers=[]
 for tier in ['simple','advanced','entrepreneur']:
  ctx=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True);page=ctx.new_page();install(page,tier);lang(page,'en')
  go(page,'/app/billing');cards=page.locator('.price-card');assert cards.count()==3
  simple=cards.nth(0).inner_text();advanced=cards.nth(1).inner_text();entrepreneur=cards.nth(2).inner_text()
  for text in ['Quotes and credit notes','Line and invoice discounts','Camera-assisted contact import','Payment tracking','Recurring invoices']:assert text in simple,text
  for text in ['Quotes and credit notes','Line and invoice discounts','Camera-assisted contact import']:assert text not in advanced,text
  assert 'Custom logo and document accent colour' in advanced;assert 'Payroll statements (manual)' in entrepreneur;assert 'not for sale' in page.locator('.price-card').first.inner_text()
  billing=[cards.nth(i).locator('.plan-list').inner_text() for i in range(3)]
  name=f'billing-{tier}-1440.png';page.screenshot(path=str(OUT/name),full_page=True);shots.append(name)
  go(page,'/');assert [page.locator('.price-card').nth(i).locator('.plan-list').inner_text() for i in range(3)]==billing
  go(page,'/signin','h1');assert page.locator('[data-action="open-demo"]').count()==3
  assert 'Quotes and credit notes' in page.locator('[data-plan="simple"]').inner_text();assert 'Custom logo and document accent colour' in page.locator('[data-plan="advanced"]').inner_text()
  go(page,'/app/settings','#settings-form');expand(page)
  assert bool(page.locator('[data-company-logo]').count())==(tier!='simple');assert bool(page.locator('[name="documentLayout"]').count())==(tier=='entrepreneur');assert bool(page.locator('[name="workspaceAccent"]').count())==(tier=='entrepreneur')
  go(page,'/app/doc/draft','.editor-form');assert page.locator('[data-payment-reference-field="scheme"]').count()==1;go(page,'/app/recurring');assert page.locator('[data-action="open-recurring"]').count() or page.locator('[data-action="new-recurring-template"]').count() or 'recurring' in page.content()
  tiers.append({'tier':tier,'allCommonFeaturesAccuratelyShown':True,'actualLogoAndAppearanceGatesVerified':True,'sameLandingBillingFeatureLists':True});ctx.close();print('D141 tier',tier,'PASS',flush=True)
 results['tiers']=tiers
 # Existing financial fixture includes issued reference, partial cash, credit,
 # recurring links, multiple document languages and reversal histories.
 ctx=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True);page=ctx.new_page();page.on('dialog',lambda dialog:dialog.accept());install(page);lang(page,'en');before=page.evaluate(READ)
 go(page,'/app/settings','#settings-form');open_payment(page)
 assert not page.locator('[data-ux-section="swedish-agreement"]').evaluate('e=>e.open')
 assert page.locator('[name="iban"]').is_visible();assert not page.locator('[name="bankgiro"]').is_visible()
 # Unsaved values, expanded sections and actual focus survive every required switch.
 field(page,'bank').fill('Åä Synthetic holder');field(page,'iban').fill('FI2112345600000785');field(page,'bic').fill('NDEAFIHH');field(page,'paymentProfileCountry').select_option('SE')
 assert page.locator('[data-ux-section="swedish-agreement"]').evaluate('e=>e.open');field(page,'bankgiro').fill('1234567');field(page,'swedishOcrMode').select_option('ocr4');field(page,'swedishOcrLengths').fill('12, 14')
 switches=['en','fi','en','et','sv','et','fi','sv','fi','et','en','et','de','en']
 reveal_control(page.locator('[data-ux-section="reference-help"] > summary')).click()
 for locale in switches:
  lang(page,locale)
  for name,value in [('bank','Åä Synthetic holder'),('iban','FI2112345600000785'),('bic','NDEAFIHH'),('paymentProfileCountry','SE'),('bankgiro','1234567'),('swedishOcrMode','ocr4'),('swedishOcrLengths','12, 14')]:assert page.locator(f'[name="{name}"]').input_value()==value
  assert page.locator('[data-ux-section="swedish-agreement"]').evaluate('e=>e.open');assert page.evaluate(READ)==before
  if locale in KEYS:
   for expected_message in KEYS[locale]:assert expected_message in page.locator('#settings-form').inner_text(),(locale,expected_message)
 # Native disclosure semantics, named controls, Enter/Space keyboard toggling.
 summary=page.locator('[data-ux-section="reference-help"] > summary');summary.focus()
 if summary.evaluate('e=>e.parentElement.open'):summary.press('Enter')
 summary.press('Enter');assert summary.evaluate('e=>e.parentElement.open');summary.press('Space');assert not summary.evaluate('e=>e.parentElement.open');summary.press('Enter')
 named=page.locator('#settings-form input:not([type="hidden"]),#settings-form select').evaluate_all("es=>es.filter(e=>!e.labels?.length&&!e.getAttribute('aria-label')&&!e.getAttribute('aria-labelledby')).map(e=>e.name)");assert not named,named
 page.locator('[name="swedishOcrLengths"]').focus();field(page,'paymentProfileCountry').select_option('FI');assert page.locator('[data-ux-section="swedish-agreement"]').evaluate('e=>e.open');assert page.locator('[name="swedishOcrLengths"]').input_value()=='12, 14'
 field(page,'paymentProfileCountry').select_option('SE');save(page);after=page.evaluate(READ)
 assert [d for d in after['documents'] if d['status']!='draft']==[d for d in before['documents'] if d['status']!='draft']
 for old_doc,new_doc in zip(before['documents'],after['documents']):
  for key in ['paymentReference','documentLanguage','currency','number','paymentReferenceFrozen','fieldVisibility']:assert new_doc.get(key)==old_doc.get(key),key
 assert after['paymentLedger']==before['paymentLedger'];assert after['creditAllocations']==before['creditAllocations'];assert after['recurringTemplates']==before['recurringTemplates'];page.reload(wait_until='networkidle');page.wait_for_selector('#settings-form');reloaded=page.evaluate(READ)
 if reloaded!=after:
  (OUT/'reload-diagnostic.json').write_text(json.dumps({'afterSave':after,'afterReload':reloaded},ensure_ascii=False,indent=2),encoding='utf-8')
 # Existing model initialization materializes this omitted default on reload;
 # assert that exact normalization, never waive a banking/history difference.
 expected=json.loads(json.dumps(after));expected['settings']['documentFieldVisibility']['receiptPaymentInfo']=True;expected['_storageRevision']+=1
 assert reloaded==expected
 results['languageSwitches']={'sequence':switches,'unsavedInputsAndIssuedFinancialHistoryPreserved':True,'nativeKeyboardDisclosureAndAccessibleNames':True}
 # Visible validation and original fixed-length constraints remain active.
 open_payment(page);field(page,'swedishOcrLengths').fill('1, 26');save(page);assert 'Enter one or two permitted fixed lengths from 2 to 25.' in page.locator('.toast').inner_text();field(page,'swedishOcrLengths').fill('12, 14');save(page)
 # Existing workspace defaults + actual authenticated v2 verification/restore UI.
 before_restore=page.evaluate(READ);encoded=page.evaluate("async()=>{const b=await import('./src/backup.js');return b.encryptBackup(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')),'D141 synthetic restore only')}")
 go(page,'/app/backups','[data-form="backup-import"]');reveal_control(page.locator('#backup-file')).set_input_files({'name':'d141-synthetic.ipbackup','mimeType':'application/json','buffer':encoded.encode()});reveal_control(page.locator('#backup-import-password')).fill('D141 synthetic restore only');reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click();page.wait_for_selector('[data-action="confirm-backup-restore"]')
 if page.locator('#backup-review-ack').count():reveal_control(page.locator('#backup-review-ack')).check()
 reveal_control(page.locator('[data-action="confirm-backup-restore"]')).click();page.wait_for_url('**/#/app/dashboard');restored=page.evaluate(READ);assert restored['id']!=before_restore['id']
 for key in ['org','settings','documents','clients','catalog']:assert restored[key]==before_restore[key],key
 for key in ['paymentLedger','creditAllocations','paymentReminders','recurringTemplates']:
  assert len(restored[key])==len(before_restore[key]);assert [{k:v for k,v in x.items() if k!='workspaceId'} for x in restored[key]]==[{k:v for k,v in x.items() if k!='workspaceId'} for x in before_restore[key]]
 results['existingAndRestored']={'issuedDocumentsExact':True,'settingsExact':True,'partialPaymentAndCreditHistoryExactExceptWorkspaceId':True,'recurringRelationshipsRetained':True,'v2ActuallyVerifiedAndRestored':True}
 # FI/EE/RF/SE actual editor contexts and PDFs, no new eligibility resolver.
 banking=[]
 for profile,scheme,currency in [('FI','fiDomestic','EUR'),('EE','eeDomestic','EUR'),('OTHER','iso11649','EUR'),('SE','seOcr','SEK')]:
  go(page,'/app/settings','#settings-form');open_payment(page);field(page,'paymentProfileCountry').select_option(profile);field(page,'currency').select_option(currency);save(page)
  go(page,'/app/doc/draft','.editor-form');reveal_control(page.locator('[data-client-field="name"]')).fill('Synthetic payer');reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('D141 service');reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('100');reveal_control(page.locator('[data-doc-field="currency"]')).select_option(currency)
  reveal_control(page.locator('[data-payment-profile-field]')).select_option(profile)
  if profile=='SE':
   reveal_control(page.locator('[data-se-ocr-mode]')).select_option('ocr4');assert page.evaluate("document.activeElement.matches('[data-se-ocr-mode]')");assert page.locator('[data-ux-section="document-swedish-agreement"]').evaluate('e=>e.open')
  reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option(scheme);old=page.locator('[data-payment-reference-field="value"]').input_value();reveal_control(page.locator('[data-action="generate-payment-reference"]')).click();page.wait_for_function("old=>{const e=document.querySelector('[data-payment-reference-field=value]');return e?.value&&e.value!==old&&e.getAttribute('aria-invalid')==='false'}",arg=old)
  ref=page.locator('[data-payment-reference-field="value"]').input_value()
  if profile=='FI':
   reveal_control(page.locator('[data-visibility-field="bankBarcode"]')).check();reveal_control(page.locator('[data-visibility-field="virtualBankBarcode"]')).check()
  text=pdf_download(page,'payment-'+profile.lower());assert ref.replace(' ','') in text.replace(' ','');assert currency in text or '€' in text or 'kr' in text
  banking.append({'profile':profile,'scheme':scheme,'currency':currency,'generatedReference':ref,'downloadedSearchablePdfVerified':True})
 results['banking']=banking
 # Six languages including longer German labels, every required width, all tiers.
 layout=[]
 for tier in ['simple','advanced','entrepreneur']:
  page.evaluate("async tier=>{const db=await import('./src/db.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active'));w.plan=tier;await db.writeWorkspace(w)}",tier);page.reload(wait_until='networkidle')
  for locale in ['en','fi','et','sv','de','pt-PT']:
   print('D141 responsive',tier,locale,flush=True)
   lang(page,locale)
   for route,selector in [('/','h1'),('/signin','h1'),('/app/settings','#settings-form'),('/app/doc/draft','.editor-form'),('/app/documents','h1'),('/app/more','h1'),('/app/backups','h1')]:
    go(page,route,selector)
    if route in ['/app/settings','/app/doc/draft']:expand(page)
    for width in WIDTHS:
     page.set_viewport_size({'width':width,'height':1000});geometry(page);layout.append([tier,locale,route,width])
    if tier=='entrepreneur' and locale in ['fi','sv'] and route in ['/app/settings','/signin']:
     page.set_viewport_size({'width':390,'height':1000});name=f'{locale}-{route.split("/")[-1]}-390.png';page.screenshot(path=str(OUT/name),full_page=True);shots.append(name)
 go(page,'/app/settings','#settings-form');expand(page);lang(page,'en')
 for theme in ['dark','light']:
  page.locator('[data-action="toggle-theme"]').click()
  assert page.locator('.app-shell').get_attribute('data-theme')==theme
  for width in [390,1440]:
   page.set_viewport_size({'width':width,'height':1000});geometry(page);name=f'payment-settings-{theme}-{width}.png';page.screenshot(path=str(OUT/name),full_page=True);shots.append(name);crop=f'payment-section-{theme}-{width}.png';page.locator('#settings-form [data-ux-section="payment"]').screenshot(path=str(OUT/crop));shots.append(crop)
 results['responsive']={'visits':len(layout),'cases':layout,'widths':WIDTHS,'internalControlsAndPageBoundsPassed':True,'darkAndLightPaymentSettings':True};ctx.close()
 # Synthetic product/family/studio labels are injected into one isolated module
 # response, never the owner's source. Real IndexedDB and a previous backup persist.
 ctx=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True,service_workers='block');page=ctx.new_page();install(page,'simple');lang(page,'en');control_before=page.evaluate(READ);page.reload(wait_until='networkidle');page.wait_for_selector('.stat-grid');original=page.evaluate(READ);control_expected=json.loads(json.dumps(control_before));control_expected['_storageRevision']=original['_storageRevision'];assert original==control_expected;revision_delta=original['_storageRevision']-control_before['_storageRevision'];assert revision_delta in [0,1];old_backup=page.evaluate("async()=>{const b=await import('./src/backup.js'),d=await import('./src/db.js');return b.encryptBackup(await d.readWorkspace(localStorage.getItem('invoicepico_active')),'D141 synthetic brand backup')}")
 source=(ROOT/'src/display-branding.js').read_text(encoding='utf-8').replace("product:'InvoicePico',family:'Company Tools',studio:'EggHeadStudio'","product:'ExampleProduct',family:'ExampleFamily',studio:'ExampleStudio'")
 page.route('**/src/display-branding.js',lambda route:route.fulfill(body=source,content_type='application/javascript'));page.reload(wait_until='networkidle');page.wait_for_selector('.stat-grid');assert 'ExampleProduct' in page.locator('.brand-lockup').inner_text();assert 'ExampleFamily' in page.locator('.brand-lockup').inner_text();assert 'ExampleStudio' in page.locator('.brand-lockup').inner_text();assert 'ExampleProduct | ExampleFamily' in page.title();expected_brand=json.loads(json.dumps(original));expected_brand['_storageRevision']+=revision_delta;assert page.evaluate(READ)==expected_brand
 go(page,'/app/help');assert 'ExampleProduct belongs to the ExampleFamily product family and is developed by ExampleStudio.' in page.locator('body').inner_text()
 go(page,'/app/doc/draft','.editor-form');assert page.locator('#document-language').input_value()=='de';reveal_control(page.locator('[data-client-field="name"]')).fill('InvoicePico user-owned business');reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Synthetic branded service');reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('10');text=pdf_download(page,'synthetic-brand');assert 'Erstellt mit ExampleProduct' in text;assert 'InvoicePico user-owned business' in text
 assert page.evaluate("async text=>{const b=await import('./src/backup.js');return (await b.verifyBackup(text,'D141 synthetic brand backup')).version}",old_backup)==2
 identity=page.evaluate("async()=>{const c=(await import('./src/app-config.js')).INVOICEPICO_CONFIG;return {id:c.id,base:c.basePath,db:c.storage.databaseName,format:c.backup.format}}")
 assert identity=={'id':'invoicepico','base':'/CompanyTools/InvoicePico/','db':'invoicepico-local-v1','format':'invoicepico.encrypted-backup'}
 results['syntheticBrand']={'actualRenderedNavigationHelpAndPdfChanged':True,'issuedDataAndOldBackupUnchanged':True,'identity':identity,'ownerSourceNotEdited':True,'sameInitializationRevisionDeltaAsUnbrandedControl':revision_delta};ctx.close();browser.close()
 (OUT/'acceptance.json').write_text(json.dumps({'result':'PASS','results':results,'screenshots':shots},ensure_ascii=False,indent=2),encoding='utf-8');print('PASS D141 product, payment, restore, responsive and synthetic branding acceptance',flush=True)
