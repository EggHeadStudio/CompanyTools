"""Repeated language changes retain drafts, active errors, dialog fields and restore review."""
import json
from playwright.sync_api import sync_playwright
from d1_3_2_browser_support import OUT,READ,lang,go,install,geometry,SWITCHES
from ux_controls import reveal_control
results=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True)
 for touch in [False,True]:
  context=browser.new_context(viewport={'width':390 if touch else 1440,'height':1000},is_mobile=touch,has_touch=touch,reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());install(page)
  go(page,'/app/doc/draft','.editor-form');lang(page,'et')
  field=reveal_control(page.locator('[data-line="0"][data-lfield="description"]'));field.fill('Ää Öö Åå — user-owned Service Αθήνα Київ');reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('123.45');reveal_control(page.locator('[data-action="save-doc"]')).click();page.wait_for_function("document.querySelector('[data-save-state]')?.dataset.state==='saved'")
  before=page.evaluate(READ);route=page.url;node=field.element_handle()
  for locale in SWITCHES:
   lang(page,locale);assert page.url==route;assert node.evaluate('e=>e.isConnected');assert field.input_value()=='Ää Öö Åå — user-owned Service Αθήνα Київ';assert page.locator('#document-language').input_value()=='de';assert page.evaluate(READ)==before;geometry(page)
  # Live edits before the user presses Save; allow the existing autosave to run.
  field.fill('Öö Årsservice — unsubmitted invoice edit')
  for locale in SWITCHES:
   lang(page,locale);assert node.evaluate('e=>e.isConnected');assert field.input_value()=='Öö Årsservice — unsubmitted invoice edit';assert page.locator('#document-language').input_value()=='de';assert page.locator('[data-line="0"][data-lfield="price"]').input_value()=='123.45'
  reveal_control(page.locator('[data-action="save-doc"]')).click();page.wait_for_function("document.querySelector('[data-save-state]')?.dataset.state==='saved'");after=page.evaluate(READ)
  for key in ['paymentLedger','creditAllocations','paymentReminders','recurringTemplates']:assert after[key]==before[key]
  assert [d for d in after['documents'] if d['id']!='draft']==[d for d in before['documents'] if d['id']!='draft']
  go(page,'/app/doc/invoice-issued','.editor-form')
  for action,form,field_name in [('open-payment','invoice-payment','note'),('create-credit-note','create-credit-note','reason'),('create-payment-reminder','payment-reminder','message'),('reverse-payment','payment-reversal','reason')]:
   lang(page,'et');reveal_control(page.locator(f'[data-action="{action}"]').first).click();modal=page.locator(f'[data-form="{form}"]');modal.wait_for();control=reveal_control(modal.locator(f'[name="{field_name}"]'));control.fill('Säilytä tämä — Ää Åå user data');original=page.evaluate(READ);control_node=control.element_handle()
   for locale in SWITCHES:
    lang(page,locale);assert modal.is_visible();assert control_node.evaluate('e=>e.isConnected');assert control.input_value()=='Säilytä tämä — Ää Åå user data';assert page.evaluate(READ)==original
   if form=='invoice-payment':
    lang(page,'et')
    reveal_control(modal.locator('[name="amount"]')).fill('0');reveal_control(modal.locator('button[type="submit"]')).click();page.wait_for_selector('.toast');assert 'Maksesumma peab olema suurem kui null.' in page.locator('.toast').inner_text();lang(page,'sv');assert 'Betalningsbeloppet måste vara större än noll.' in page.locator('.toast').inner_text();lang(page,'et');assert 'Maksesumma peab olema suurem kui null.' in page.locator('.toast').inner_text();assert page.evaluate(READ)==original
   reveal_control(page.locator('[data-action="close-modal"]')).click();modal.wait_for(state='detached')
  go(page,'/app/recurring','main h1');reveal_control(page.locator('[data-action="edit-recurring-template"]').first).click();recurring=page.locator('[data-form="recurring-template"]');recurring.wait_for();name=reveal_control(recurring.locator('[name="templateName"]'));name.fill('Öö Årsservice — unsubmitted');node=name.element_handle();original=page.evaluate(READ)
  for locale in SWITCHES:
   lang(page,locale);assert node.evaluate('e=>e.isConnected');assert name.input_value()=='Öö Årsservice — unsubmitted';assert page.evaluate(READ)==original;geometry(page)
  reveal_control(page.locator('[data-action="close-modal"]').first).click();go(page,'/app/doc/invoice-issued','.editor-form')
  # Opening the native lifecycle selector and changing language cannot assign an automatic status.
  select=reveal_control(page.locator('[data-invoice-status-select]'));select.click();lang(page,'en');page.keyboard.press('Escape');assert select.input_value()=='sent';assert select.locator('option').evaluate_all('es=>es.map(e=>e.value)')==['draft','sent','cancelled'];lang(page,'et')
  # Real encrypted-file authentication and review, without changing financial records.
  text=page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),b=await import('./src/backup.js');return b.encryptBackup(f.c2Fixture(),f.C2_PASSWORD)}")
  go(page,'/app/backups','[data-form="backup-import"]');reveal_control(page.locator('#backup-file')).set_input_files({'name':'d132-review.ipbackup','mimeType':'application/json','buffer':text.encode()});reveal_control(page.locator('#backup-import-password')).fill('C2 synthetic only - strong test passphrase');reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click();page.wait_for_selector('[data-action="confirm-backup-restore"]');original=page.evaluate(READ)
  for locale,expected in [('en','Confirm restore'),('et','Kinnita taastamine'),('sv','Bekräfta återställning'),('et','Kinnita taastamine'),('en','Confirm restore'),('et','Kinnita taastamine'),('sv','Bekräfta återställning'),('fi','Vahvista palautus'),('sv','Bekräfta återställning')]:
   lang(page,locale);assert page.locator('[data-action="confirm-backup-restore"]').is_visible();assert page.evaluate(READ)==original
   if expected:assert page.locator('[data-action="confirm-backup-restore"]').inner_text().strip()==expected
  for locale in SWITCHES:
   lang(page,locale);assert page.locator('[data-backup-review]').is_visible();assert page.evaluate(READ)==original
  page.screenshot(path=str(OUT/f'switch-restore-review-et-sv-{390 if touch else 1440}.png'))
  page.evaluate("async()=>{const db=await import('./src/db.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active'));w.org.currency='USD';await db.writeWorkspace(w)}");page.reload(wait_until='networkidle');go(page,'/app/dashboard','.stat-grid');non_eur=page.evaluate(READ)
  for locale,caption in [('et','Registreeritud maksed · viimased seitse kuud · USD'),('sv','Registrerade betalningar · de senaste sju månaderna · USD')]:
   lang(page,locale)
   if caption:assert page.locator('[data-i18n-param-currency]').inner_text()==caption
   assert page.evaluate(READ)==non_eur
  for document,target,key,en,fi,number in [('credit','invoice-issued','Original invoice reference','Original invoice number','Alkuperäisen laskun numero','INV-C2-1'),('converted','quote','From quote','From quote','Tarjouksesta','QTE-C2-1')]:
   lang(page,'en');go(page,'/app/doc/'+document,'.editor-form');link=reveal_control(page.locator('a.btn[href="#/app/doc/'+target+'"]'));element=link.element_handle();source_before=page.evaluate(READ)
   assert link.get_attribute('data-no-i18n') is None
   for locale,expected in [('en',en),('fi',fi),('et','Algse arve number' if document=='credit' else 'Pakkumisest'),('sv','Ursprungsfakturans nummer' if document=='credit' else 'Från offert')]:
    lang(page,locale);assert element.evaluate('e=>e.isConnected');assert link.locator('[data-no-i18n]').inner_text()==number
    if expected:assert link.locator('[data-i18n-key]').inner_text()==expected
    assert ' ? ' not in link.inner_text();assert page.evaluate(READ)==source_before
  go(page,'/app/settings','#settings-form');source_before=page.evaluate(READ)
  for locale,expected in [('et','Ettevõtja'),('sv','Företagare')]:
   lang(page,locale);assert page.locator('.settings-side .chip [data-i18n-key="Entrepreneur"]').inner_text()==expected;assert page.evaluate(READ)==source_before
  assert not errors,errors;results.append({'touch':touch,'draftSwitches':len(SWITCHES),'liveInvoiceEditSwitchesBeforeSave':len(SWITCHES),'unsavedRecurringEditSwitches':len(SWITCHES),'dynamicDialogs':4,'switchesPerDialog':len(SWITCHES),'activeValidationTranslated':True,'nativeLifecycleOnly':True,'restoreReviewSwitches':9,'nonEurChartSwitches':2,'sourceLinkSwitchChecks':8,'settingsPlanCaptionChecks':2,'userDataAndFinancialRecordsUnchanged':True,'pageErrors':errors});context.close();print('PASS repeated language switching',touch,flush=True)
 browser.close()
(OUT/'et-sv-language-switch.json').write_text(json.dumps({'result':'PASS','contexts':results},indent=2),encoding='utf-8')
