"""Focused native browser/IndexedDB payment UX, with real confirmations and events."""
import json,os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_PAYMENT_UX_OUTPUT',str(ROOT/'docs/evidence/invoice-payment-status-ux')));OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
READ="async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
results=[];install_sequence=0
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True)
 for tier in ['simple','advanced','entrepreneur']:
  for touch in [False,True]:
   context=browser.new_context(viewport={'width':390 if touch else 1440,'height':1000},is_mobile=touch,has_touch=touch,reduced_motion='reduce');page=context.new_page();errors=[];dialogs=[];answers=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   def dialog(d):
    dialogs.append(d.message)
    if answers and not answers.pop(0):d.dismiss()
    else:d.accept()
   page.on('dialog',dialog);page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en')
   def install(state,currency='EUR',no_reference=False):
    global install_sequence
    install_sequence+=1
    page.evaluate("""async x=>{const f=await import('./tests/invoice_payment_status_fixture.mjs'),db=await import('./src/db.js'),w=f.paymentStatusFixture(x.tier,x.state,x.currency,String(x.instance));if(x.no_reference)w.documents[0].paymentReference={scheme:'none',value:'',unsupportedScheme:''};await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/doc/invoice'}""",{'tier':tier,'state':state,'currency':currency,'no_reference':no_reference,'instance':install_sequence});page.reload(wait_until='networkidle');page.wait_for_selector('[data-invoice-status-select]')
   def expected_amount(value,currency='EUR'):
    return page.evaluate("async x=>{const {formatPaymentInputAmount}=await import('./src/invoice-payment-ui.js'),{documentLocale}=await import('./src/i18n.js');return formatPaymentInputAmount(x.value,x.currency,documentLocale(document.querySelector('[data-interface-language]').value))}",{'value':value,'currency':currency})
   def status(key):page.wait_for_function("key=>document.querySelector('[data-effective-status-key]')?.dataset.effectiveStatusKey===key",arg=key)
   def open_payment():
    reveal_control(page.locator('[data-action="open-payment"]')).click();page.wait_for_selector('[data-form="invoice-payment"]');return page.locator('[data-form="invoice-payment"]')
   cases=page.evaluate("async()=>(await import('./tests/invoice_payment_status_fixture.mjs')).STATUS_CASES")
   for state,key in cases.items():
    install(state);before=page.evaluate(READ);status(key)
    options=page.locator('[data-doc-field="status"] option').evaluate_all('es=>es.map(e=>({value:e.value,disabled:e.disabled}))')
    assert [o['value'] for o in options if not o['disabled']]==['draft','sent','cancelled']
    assert [o['value'] for o in options]==['draft','sent','cancelled']
    assert not any(o['disabled'] for o in options)
    assert page.locator('[data-doc-field="status"]').input_value()==before['documents'][0]['status']
    assert page.locator('[data-doc-field="status"] option:checked').inner_text()==before['documents'][0]['status'].capitalize()
    if state=='overduePartial':
     assert page.locator('[data-invoice-effective-status] [data-effective-status-detail]').inner_text()=='Partially paid'
     assert page.locator('.invoice-payment-card [data-effective-status-detail]').inner_text()=='Partially paid'
    geometry=page.locator('.document-details-card').evaluate("e=>{const r=e.getBoundingClientRect();return [...e.querySelectorAll('input,select,[data-invoice-effective-status]')].filter(n=>n.getClientRects().length).every(n=>{const b=n.getBoundingClientRect();return b.left>=r.left-1&&b.right<=r.right+1})}");assert geometry,(tier,touch,state)
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),(tier,touch,state)
    assert page.evaluate(READ)==before
    if state in ['paid','credit','mixed']:
     assert page.locator('[data-action="open-payment"]').count()==0
     page.evaluate("()=>{const b=document.createElement('button');b.dataset.action='open-payment';b.dataset.id='invoice';b.textContent='Synthetic zero-balance guard';b.style.cssText='position:fixed;top:100px;left:20px;z-index:10000';document.body.append(b)}");reveal_control(page.get_by_text('Synthetic zero-balance guard',exact=True)).click();assert not page.locator('[data-form="invoice-payment"]').count();assert page.evaluate(READ)==before
   # No manual Paid/Overdue assignment even from a forged native option/change.
   install('manual-guard');before=page.evaluate(READ)
   for forged in ['paid','overdue']:
    page.locator('[data-doc-field="status"]').evaluate("(e,value)=>{e.add(new Option(value,value));e.value=value;e.dispatchEvent(new Event('change',{bubbles:true}))}",forged);assert page.locator('[data-doc-field="status"]').input_value()=='sent';status('Sent');assert page.evaluate(READ)==before
   # Every UI locale opens with its own accepted number format; switching retains edits.
   install('localization');before=page.evaluate(READ);languages=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(l=>l.code)")
   for lang in languages:
    reveal_control(page.locator('[data-interface-language]')).select_option(lang);form=open_payment();amount=form.locator('[name="amount"]');assert amount.input_value()==expected_amount(100050)
    assert form.locator('[name="transactionReference"]').input_value()=='' and not form.locator('[name="transactionReference"]').get_attribute('required')
    assert form.locator('[data-payment-invoice-number]').inner_text()=='INV-UX-0001';assert form.locator('[data-payment-customer]').inner_text()=='Müller & Öst synthetic customer';assert form.locator('[data-payment-invoice-reference]').inner_text()=='559582243294671'
    bad=form.evaluate("async(e,l)=>{const {t}=await import('./src/i18n.js');return [...e.querySelectorAll('[data-i18n-key]')].filter(n=>n.textContent!==t(n.dataset.i18nKey,l)).map(n=>n.dataset.i18nKey)}",lang);assert not bad,(lang,bad)
    if tier=='entrepreneur' and lang in ['en','fi','et','sv']:page.screenshot(path=str(OUT/f'after-dialog-{lang}-{390 if touch else 1440}.png'))
    edited=expected_amount(25000);reveal_control(amount).fill(edited);reveal_control(form.locator('[name="note"]')).fill('Keep Ää and invoice language');node=amount.element_handle();reveal_control(page.locator('[data-interface-language]')).select_option('en' if lang!='en' else 'fi');assert node.evaluate('e=>e.isConnected');assert amount.input_value()==edited;assert form.locator('[name="note"]').input_value()=='Keep Ää and invoice language';assert page.evaluate(READ)==before
    reveal_control(page.locator('[data-action="close-modal"]')).click();form.wait_for(state='detached');assert page.evaluate(READ)==before
   # A committed partial and full payment, explicit dismissal, duplicate-submit guard.
   install('workflow');reveal_control(page.locator('[data-interface-language]')).select_option('fi' if touch else 'en');before=page.evaluate(READ);invoice_before=before['documents'][0];form=open_payment();amount=form.locator('[name="amount"]');assert amount.input_value()==expected_amount(100050)
   start_prompts=len(dialogs)
   for invalid in ['','0','-1','abc',expected_amount(100051)]:
    reveal_control(amount).fill(invalid);reveal_control(form.locator('button[type="submit"]')).click();assert page.evaluate(READ)['paymentLedger']==[];assert form.is_visible()
   assert len(dialogs)==start_prompts
   reveal_control(amount).fill(expected_amount(25000));retained=amount.input_value();reveal_control(page.locator('[data-interface-language]')).select_option('sv');assert amount.input_value()==retained
   answers.append(False);reveal_control(form.locator('button[type="submit"]')).click();assert page.evaluate(READ)==before and form.is_visible()
   form.evaluate('e=>{e.requestSubmit();e.requestSubmit()}');form.wait_for(state='detached');status('Partially paid');w=page.evaluate(READ);assert [e['amountMinorUnits'] for e in w['paymentLedger']]==[25000];assert w['paymentLedger'][0]['transactionReference']=='';assert w['documents'][0]==invoice_before
   page.reload(wait_until='networkidle');status('Partially paid');form=open_payment();assert form.locator('[name="amount"]').input_value()==expected_amount(75050);assert form.locator('[name="transactionReference"]').input_value()=='';reveal_control(form.locator('[name="transactionReference"]')).fill('User supplied statement entry');reveal_control(form.locator('button[type="submit"]')).click();form.wait_for(state='detached');status('Paid');w=page.evaluate(READ);assert len(w['paymentLedger'])==2 and sum(e['amountMinorUnits'] for e in w['paymentLedger'])==100050;assert w['paymentLedger'][1]['transactionReference']=='User supplied statement entry';assert w['documents'][0]==invoice_before
   page.reload(wait_until='networkidle');status('Paid');reveal_control(page.locator('[data-doc-field="status"]')).select_option('cancelled');assert page.locator('[data-doc-field="status"]').input_value()=='sent';status('Paid');assert page.evaluate(READ)['documents'][0]==invoice_before
   if tier=='entrepreneur':page.screenshot(path=str(OUT/f'after-paid-header-{390 if touch else 1440}.png'))
   reveal_control(page.locator('[data-action="reverse-payment"]').first).click();form=page.locator('[data-form="payment-reversal"]');reveal_control(form.locator('[name="reason"]')).fill('Synthetic returned payment');reveal_control(form.locator('button[type="submit"]')).click();form.wait_for(state='detached');status('Partially paid');w=page.evaluate(READ);assert len(w['paymentLedger'])==3 and w['paymentLedger'][-1]['type']=='reversal';assert w['documents'][0]==invoice_before
   # Actual credit allocation and reversal refresh the same invoice header.
   reveal_control(page.locator('[data-interface-language]')).select_option('en');install('creditReversed');before=page.evaluate(READ);invoice_before=before['documents'][0];page.evaluate("location.hash='#/app/doc/credit'");reveal_control(page.locator('[data-action="open-credit-allocation"]')).click();form=page.locator('[data-form="credit-allocation"]');reveal_control(form.locator('[name="amount"]')).fill('250.00');reveal_control(form.locator('button[type="submit"]')).click();form.wait_for(state='detached');page.evaluate("location.hash='#/app/doc/invoice'");status('Partially credited');assert page.evaluate(READ)['documents'][0]==invoice_before
   page.evaluate("location.hash='#/app/doc/credit'");reveal_control(page.locator('[data-action="reverse-credit-allocation"]').first).click();form=page.locator('[data-form="credit-allocation-reversal"]');reveal_control(form.locator('[name="reason"]')).fill('Synthetic credit reversal');reveal_control(form.locator('button[type="submit"]')).click();form.wait_for(state='detached');page.evaluate("location.hash='#/app/doc/invoice'");status('Sent');assert page.evaluate(READ)['documents'][0]==invoice_before
   install('no-reference',no_reference=True);before=page.evaluate(READ);form=open_payment();assert not form.locator('[data-payment-invoice-reference]').count();assert form.locator('[data-payment-invoice-number]').inner_text()=='INV-UX-0001';assert form.locator('[name="transactionReference"]').input_value()=='';assert page.evaluate(READ)==before;reveal_control(page.locator('[data-action="close-modal"]')).click()
   install('jpy','JPY');form=open_payment();assert form.locator('[name="amount"]').input_value()==expected_amount(1000,'JPY');reveal_control(page.locator('[data-action="close-modal"]')).click()
   assert not errors,errors;results.append({'tier':tier,'touch':touch,'statusCases':len(cases),'locales':len(languages),'partialMinorUnits':25000,'remainingMinorUnits':75050,'paidMinorUnits':100050,'duplicateEvents':False,'snapshotsUnchanged':True,'paymentReversal':True,'creditAllocationAndReversal':True,'referenceAndOptionalBankReference':True,'missingReferenceDoesNotGenerateOne':True,'zeroMinorUnitCurrency':True,'pageErrors':errors});print('PASS focused',tier,'touch' if touch else 'desktop',flush=True);context.close()
 # Two real tabs sharing IndexedDB: stale review cannot overpay; retry keeps its values.
 context=browser.new_context(reduced_motion='reduce');a=context.new_page();a.on('dialog',lambda d:d.accept());a.goto(BASE,wait_until='networkidle');reveal_control(a.locator('[data-interface-language]')).select_option('en');a.evaluate("async()=>{const f=await import('./tests/invoice_payment_status_fixture.mjs'),db=await import('./src/db.js'),w=f.paymentStatusFixture('simple','stale');await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/doc/invoice'}");a.reload(wait_until='networkidle');reveal_control(a.locator('[data-action="open-payment"]')).click();reveal_control(a.locator('[name="note"]')).fill('Keep stale review note');b=context.new_page();b.on('dialog',lambda d:d.accept());b.goto(BASE+'#/app/doc/invoice',wait_until='networkidle');reveal_control(b.locator('[data-action="open-payment"]')).click();reveal_control(b.locator('[data-form="invoice-payment"] [name="amount"]')).fill('250.00');reveal_control(b.locator('[data-form="invoice-payment"] button[type="submit"]')).click();b.wait_for_selector('[data-form="invoice-payment"]',state='detached')
 form=a.locator('[data-form="invoice-payment"]');reveal_control(form.locator('button[type="submit"]')).click();a.wait_for_function("document.querySelector('[data-payment-outstanding]')?.textContent.includes('750.50')");assert form.locator('[name="amount"]').input_value()=='1,000.50';assert form.locator('[name="note"]').input_value()=='Keep stale review note';assert len(a.evaluate(READ)['paymentLedger'])==1;reveal_control(form.locator('[name="amount"]')).fill('750.50');form.evaluate('e=>{e.requestSubmit();e.requestSubmit()}');form.wait_for(state='detached');a.wait_for_selector('[data-effective-status-key="Paid"]');assert len(a.evaluate(READ)['paymentLedger'])==2;results.append({'staleTwoTabReviewRejected':True,'editedFieldsRetained':True,'retryExactlyOneEvent':True});context.close();browser.close()
(OUT/'focused-browser.json').write_text(json.dumps(results,indent=2),encoding='utf-8');print('PASS focused payment/status UX and stale-tab retry')
