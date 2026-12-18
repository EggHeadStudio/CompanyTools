"""B.4.2 local-first payment lifecycle and responsive browser acceptance."""
import os
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
PLANS=('simple','advanced','entrepreneur')
WIDTHS=(320,375,390,430,768,1024,1440,1920)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    for plan in PLANS:
        context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,reduced_motion='reduce')
        page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)));page.on('dialog',lambda dialog:dialog.accept())
        page.goto(BASE,wait_until='networkidle');page.wait_for_selector('.landing h1')
        reveal_control(page.locator('[data-interface-language]')).select_option('en')
        page.locator('a[href="#/signin"]:visible').first.click();page.wait_for_selector('[data-action="open-demo"]')
        reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click()
        page.wait_for_url('**/#/app/dashboard');page.locator('.sidebar a[href="#/app/documents"]').click();page.wait_for_selector('#documents-results')
        reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
        reveal_control(page.locator('[data-client-field="name"]')).fill('Payment acceptance client')
        reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Payment tracking service')
        reveal_control(page.locator('[data-line="0"][data-lfield="quantity"]')).fill('1')
        reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('1250')
        reveal_control(page.locator('[data-line="0"][data-lfield="taxRate"]')).fill('0')
        reveal_control(page.locator('[data-doc-field="currency"]')).select_option('EUR')
        reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
        invoice_id=page.url.split('/').pop()
        page.wait_for_selector('.invoice-payment-card [data-action="open-payment"]')
        assert '€1,250.00' in page.locator('.invoice-payment-card').inner_text(),plan
        for width in WIDTHS:
            page.set_viewport_size({'width':width,'height':900});page.wait_for_timeout(60)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'),(plan,width)
            assert page.locator('.invoice-payment-card').is_visible(),(plan,width)
        # Record 500, reload, reject a 750.01 overpayment, then record 750.
        reveal_control(page.locator('[data-action="open-payment"]')).click()
        reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('500.00')
        reveal_control(page.locator('[data-form="invoice-payment"] [name="paymentDate"]')).fill('2026-12-10')
        reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click()
        page.wait_for_function("document.querySelector('.invoice-payment-card')?.innerText.includes('€750.00')")
        page.reload(wait_until='domcontentloaded');page.wait_for_selector('.invoice-payment-card')
        assert '€750.00' in page.locator('.invoice-payment-card').inner_text(),plan
        reveal_control(page.locator('[data-action="open-payment"]')).click()
        reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('750.01')
        reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click()
        page.wait_for_function("[...document.querySelectorAll('.toast')].some(node=>node.innerText.includes('exceeds the outstanding balance'))")
        assert page.locator('[data-form="invoice-payment"]').count()==1,plan
        reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('750.00')
        reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click()
        page.wait_for_function("document.querySelector('.invoice-payment-card [data-effective-status-key=Paid]')?.innerText==='Paid' && document.querySelector('[data-doc-field=status]')?.value==='sent' && document.querySelector('[data-invoice-effective-status] [data-effective-status-key=Paid]')?.textContent==='Paid'")
        assert '€0.00' in page.locator('.invoice-payment-card').inner_text(),plan
        page.reload(wait_until='domcontentloaded');page.wait_for_function("document.querySelector('.invoice-payment-card [data-effective-status-key=Paid]')?.innerText==='Paid' && document.querySelector('[data-doc-field=status]')?.value==='sent' && document.querySelector('[data-invoice-effective-status] [data-effective-status-key=Paid]')?.textContent==='Paid'")
        # Return the first 500 payment with an immutable reversal event.
        reveal_control(page.locator('[data-action="reverse-payment"]').first).click()
        reveal_control(page.locator('[data-form="payment-reversal"] [name="reason"]')).fill('Returned by the customer')
        reveal_control(page.locator('[data-form="payment-reversal"] button[type="submit"]')).click()
        page.wait_for_function("document.querySelector('.invoice-payment-card [data-effective-status-key=\"Partially paid\"]')?.innerText==='Partially paid' && document.querySelector('[data-doc-field=status]')?.value==='sent' && document.querySelector('[data-invoice-effective-status] [data-effective-status-key]')?.textContent==='Partially paid'")
        assert '€500.00' in page.locator('.invoice-payment-card').inner_text(),plan
        # Two competing 300 payments: IndexedDB transaction serialization must permit exactly one.
        concurrency=page.evaluate("""async(invoiceId)=>{const db=await import('./src/db.js'),model=await import('./src/model.js'),workspaceId=localStorage.getItem('invoicepico_active'),amountMinorUnits=30000,payload=n=>({operationId:'race-'+n,id:'race-entry-'+n,amountMinorUnits,currency:'EUR',paymentDate:'2026-12-10',method:'bankTransfer'});const results=await Promise.allSettled([db.recordInvoicePayment(workspaceId,invoiceId,payload('a')),db.recordInvoicePayment(workspaceId,invoiceId,payload('b'))]);const workspace=await db.readWorkspace(workspaceId),invoice=workspace.documents.find(item=>item.id===invoiceId),summary=model.calculateInvoicePaymentSummary(invoice,workspace.paymentLedger,workspaceId);return {successes:results.filter(x=>x.status==='fulfilled').length,failures:results.filter(x=>x.status==='rejected').length,summary,events:workspace.paymentLedger.filter(x=>x.invoiceId===invoiceId).length}}""",invoice_id)
        assert concurrency['successes']==1 and concurrency['failures']==1,(plan,concurrency)
        assert concurrency['summary']['outstandingMinorUnits']==20000,(plan,concurrency)
        page.reload(wait_until='domcontentloaded');page.wait_for_function("document.querySelector('.invoice-payment-card')?.innerText.includes('€200.00')")
        # Interface-language changes translate the current payment screen and retain its state.
        selector=page.locator('[data-interface-language]')
        for locale in ['fi','et','sv','nb','da','de','es','tr','fr','it','nl','pl','pt-PT','pt-BR','uk','cs','sk','hu','ro','el','lt','lv']:
            reveal_control(selector).select_option(locale)
            assert page.locator('#payment-tracking-title').inner_text(),(plan,locale)
            selector=page.locator('[data-interface-language]')
        reveal_control(selector).select_option('en')
        page.wait_for_function("document.querySelector('.invoice-payment-card')?.innerText.includes('€200.00')")
        backup=page.evaluate("""async()=>{const {readWorkspace}=await import('./src/db.js'),{encryptBackup,decryptBackup}=await import('./src/backup.js'),{calculateInvoicePaymentSummary}=await import('./src/model.js'),workspace=await readWorkspace(localStorage.getItem('invoicepico_active')),cipher=await encryptBackup(workspace,'B42-long-acceptance-passphrase',{interfaceLanguage:'en'}),restored=await decryptBackup(cipher,'B42-long-acceptance-passphrase'),invoice=restored.documents.find(item=>item.id===location.hash.split('/').pop());return {paymentCount:restored.paymentLedger.length,workspaceRemapped:restored.id!==workspace.id,summary:calculateInvoicePaymentSummary(invoice,restored.paymentLedger,restored.id),invoiceTotal:invoice.lines[0].price}}""")
        assert backup['paymentCount']==5 and backup['workspaceRemapped'] and backup['summary']['outstandingMinorUnits']==20000 and backup['invoiceTotal']==1250,(plan,backup)
        assert not errors,(plan,errors)
        print(f'PASS {plan}: partial/full/reversal, overpayment, reload, serialized race, encrypted backup, 23 locales, {len(WIDTHS)} widths')
        context.close()
    browser.close()
