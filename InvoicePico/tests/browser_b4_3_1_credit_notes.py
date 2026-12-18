"""B.4.3.1 end-to-end credit-note workflow, localization, PDF and responsive acceptance."""
import base64, os
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
PLANS=('simple','advanced','entrepreneur')
WIDTHS=(320,375,390,430,768,1024,1440,1920)
LOCALES=('en','fi','et','sv','nb','da','de','es','tr','fr','it','nl','pl','pt-PT','pt-BR','uk','cs','sk','hu','ro','el','lt','lv')

with sync_playwright() as playwright:
    browser=playwright.chromium.launch(headless=True,args=['--no-sandbox'])
    for plan in PLANS:
        context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,reduced_motion='reduce')
        page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)));page.on('dialog',lambda dialog:dialog.accept())
        page.goto(BASE,wait_until='domcontentloaded');page.evaluate("location.hash='#/signin'")
        reveal_control(page.locator('[data-interface-language]')).select_option('en')
        reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click()
        page.evaluate("location.hash='#/app/documents'")
        reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
        reveal_control(page.locator('[data-client-field="name"]')).fill('Credit acceptance customer')
        reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Consulting service')
        reveal_control(page.locator('[data-line="0"][data-lfield="quantity"]')).fill('1')
        reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('1250')
        reveal_control(page.locator('[data-line="0"][data-lfield="taxRate"]')).fill('0')
        reveal_control(page.locator('[data-doc-field="currency"]')).select_option('EUR')
        reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
        invoice_id=page.url.split('/').pop()
        page.wait_for_selector('.invoice-payment-card [data-action="open-payment"]')
        for width in WIDTHS:
            page.set_viewport_size({'width':width,'height':900});page.wait_for_timeout(50)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'),(plan,width,'invoice editor overflow')
        reveal_control(page.locator('[data-action="open-payment"]')).click()
        reveal_control(page.locator('[data-form="invoice-payment"] [name="amount"]')).fill('500.00')
        reveal_control(page.locator('[data-form="invoice-payment"] [name="paymentDate"]')).fill('2026-12-10')
        reveal_control(page.locator('[data-form="invoice-payment"] button[type="submit"]')).click()
        page.wait_for_function("document.querySelector('.invoice-payment-card')?.innerText.includes('€750.00')")
        reveal_control(page.locator('[data-action="create-credit-note"]')).click()
        row=page.locator('.credit-selection-row').first
        reveal_control(row.locator('input[type="checkbox"]')).check()
        reveal_control(row.locator('input[type="number"]')).fill('0.24')
        reveal_control(page.locator('[data-form="create-credit-note"] [name="reason"]')).fill('Agreed price correction')
        reveal_control(page.locator('[data-form="create-credit-note"] button[type="submit"]')).click()
        page.wait_for_selector('[data-action="issue-credit-note"]')
        credit_id=page.url.split('/').pop()
        assert '€300.00' in page.locator('#editor-totals').inner_text(),(plan,'partial credit amount missing')
        assert page.locator('.credit-note-card').inner_text().find('Agreed price correction')>=0,plan
        for width in WIDTHS:
            page.set_viewport_size({'width':width,'height':900});page.wait_for_timeout(50)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'),(plan,width,'credit editor overflow')
        reveal_control(page.locator('[data-action="issue-credit-note"]')).click()
        page.wait_for_selector('[data-action="open-credit-allocation"]')
        reveal_control(page.locator('[data-action="open-credit-allocation"]')).click()
        reveal_control(page.locator('[data-form="credit-allocation"] [name="amount"]')).fill('300.00')
        reveal_control(page.locator('[data-form="credit-allocation"] button[type="submit"]')).click()
        page.wait_for_function("document.querySelector('[data-credit-applied]')?.textContent.trim()==='€300.00'")
        assert '€300.00' in page.locator('.credit-note-card').inner_text(),(plan,'applied credit not visible')
        page.reload(wait_until='domcontentloaded');page.wait_for_selector('.credit-note-card')
        assert page.locator('.credit-note-card').inner_text().count('€300.00')>=1,plan
        reveal_control(page.locator(f'a[href="#/app/doc/{invoice_id}"]').first).click();page.wait_for_selector('.invoice-payment-card')
        page.wait_for_function("document.querySelector('.invoice-payment-card [data-credit-applied]')?.textContent.trim()==='€300.00'")
        assert page.locator('.linked-credit-notes a').count()==1, (plan,'invoice editor omits its linked credit note')
        card=page.locator('.invoice-payment-card').inner_text()
        assert '€1,250.00' in card and '€500.00' in card and '€300.00' in card and '€450.00' in card,(plan,card)
        # Return to the note and verify current-screen localization and retained balance state.
        page.evaluate(f"location.hash='#/app/doc/{credit_id}'");page.wait_for_selector('.credit-note-card')
        for locale in LOCALES:
            reveal_control(page.locator('[data-interface-language]')).select_option(locale)
            assert page.locator('.credit-note-card').is_visible(),(plan,locale)
            assert page.locator('[data-action="reverse-credit-allocation"]').count()==1,(plan,locale)
        reveal_control(page.locator('[data-interface-language]')).select_option('en')
        reveal_control(page.locator('[data-action="reverse-credit-allocation"]')).click()
        reveal_control(page.locator('[data-form="credit-allocation-reversal"] [name="reason"]')).fill('Reallocation requested')
        reveal_control(page.locator('[data-form="credit-allocation-reversal"] button[type="submit"]')).click()
        page.wait_for_function("document.querySelector('.credit-note-card')?.innerText.includes('€300.00')")
        assert '€300.00' in page.locator('.credit-note-card').inner_text(),plan
        page.evaluate(f"location.hash='#/app/doc/{invoice_id}'");page.wait_for_selector('.invoice-payment-card')
        assert '€750.00' in page.locator('.invoice-payment-card').inner_text(),plan
        if plan=='simple':
            race=page.evaluate("""async()=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),workspace=await db.readWorkspace(localStorage.getItem('invoicepico_active')),invoice=m.makeDocument(workspace,'invoice');invoice.number='INV-RACE-001';invoice.status='sent';invoice.issueDate='2026-12-10';invoice.dueDate='2026-12-24';invoice.clientId='race-customer';invoice.client={id:'race-customer',name:'Race Customer'};invoice.currency='EUR';invoice.lines=[{id:'race-line',description:'Concurrent settlement check',quantity:1,unit:'item',price:1000,taxRate:0,discount:0}];workspace.documents.unshift(invoice);await db.writeWorkspace(workspace);const created=await db.createInvoiceCreditNote(workspace.id,invoice.id,[{sourceLineId:'race-line',quantity:.3}],'Concurrency acceptance','race-note-op');await db.issueInvoiceCreditNote(workspace.id,created.creditNote.id);const paymentInput={operationId:'race-payment-op',amountMinorUnits:75000,currency:'EUR',paymentDate:'2026-12-12',method:'bankTransfer',transactionReference:'',note:''},creditInput={operationId:'race-credit-op',amountMinorUnits:30000,currency:'EUR',allocationDate:'2026-12-12'},results=await Promise.allSettled([db.recordInvoicePayment(workspace.id,invoice.id,paymentInput),db.applyCreditToInvoice(workspace.id,created.creditNote.id,creditInput)]),saved=await db.readWorkspace(workspace.id),savedInvoice=saved.documents.find(doc=>doc.id===invoice.id),summary=m.calculateInvoiceFinancialSummary(savedInvoice,saved.paymentLedger,saved.creditAllocations,saved.documents,saved.id),note=saved.documents.find(doc=>doc.id===created.creditNote.id),applied=saved.creditAllocations.filter(event=>event.type==='allocation'&&event.creditNoteId===note.id);let idempotent;if(results[0].status==='fulfilled')idempotent=await db.recordInvoicePayment(workspace.id,invoice.id,paymentInput);else idempotent=await db.applyCreditToInvoice(workspace.id,note.id,creditInput);return {successes:results.filter(result=>result.status==='fulfilled').length,failures:results.filter(result=>result.status==='rejected').length,outstanding:summary.outstandingMinorUnits,paid:summary.paidMinorUnits,credit:summary.creditAppliedMinorUnits,events:applied.length,idempotent:idempotent.idempotent}}""")
            assert race=={'successes':1,'failures':1,'outstanding':25000 if race['paid']==75000 else 70000,'paid':race['paid'],'credit':race['credit'],'events':1 if race['credit'] else 0,'idempotent':True},race
            competition=page.evaluate("""async()=>{const db=await import('./src/db.js'),m=await import('./src/model.js'),workspace=await db.readWorkspace(localStorage.getItem('invoicepico_active')),invoice=m.makeDocument(workspace,'invoice');invoice.number='INV-COMPETE-001';invoice.status='sent';invoice.issueDate='2026-12-10';invoice.dueDate='2026-12-24';invoice.clientId='compete-customer';invoice.client={id:'compete-customer',name:'Compete Customer'};invoice.currency='EUR';invoice.lines=[{id:'compete-line',description:'Concurrent allocation check',quantity:1,unit:'item',price:1000,taxRate:0,discount:0}];workspace.documents.unshift(invoice);await db.writeWorkspace(workspace);const created=await db.createInvoiceCreditNote(workspace.id,invoice.id,[{sourceLineId:'compete-line',quantity:.3}],'Competing applications','compete-note-op');await db.issueInvoiceCreditNote(workspace.id,created.creditNote.id);const inputs=['compete-credit-a','compete-credit-b'].map(operationId=>({operationId,amountMinorUnits:20000,currency:'EUR',allocationDate:'2026-12-12'})),results=await Promise.allSettled(inputs.map(input=>db.applyCreditToInvoice(workspace.id,created.creditNote.id,input))),saved=await db.readWorkspace(workspace.id),events=saved.creditAllocations.filter(event=>event.type==='allocation'&&event.creditNoteId===created.creditNote.id),successful=results.findIndex(result=>result.status==='fulfilled'),repeated=await db.applyCreditToInvoice(workspace.id,created.creditNote.id,inputs[successful]),foreign=m.createWorkspace('Foreign workspace','simple');await db.writeWorkspace(foreign);let crossWorkspaceRejected=false;try{await db.applyCreditToInvoice(foreign.id,created.creditNote.id,{operationId:'cross-workspace-op',amountMinorUnits:10000,currency:'EUR',allocationDate:'2026-12-12'})}catch{crossWorkspaceRejected=true}await db.deleteWorkspace(foreign.id);return {successes:results.filter(result=>result.status==='fulfilled').length,failures:results.filter(result=>result.status==='rejected').length,events:events.length,applied:events.reduce((sum,event)=>sum+event.amountMinorUnits,0),unapplied:m.creditNoteFinancialSummary(created.creditNote,saved.creditAllocations,workspace.id).unappliedMinorUnits,idempotent:repeated.idempotent,crossWorkspaceRejected}}""")
            assert competition=={'successes':1,'failures':1,'events':1,'applied':20000,'unapplied':10000,'idempotent':True,'crossWorkspaceRejected':True},competition
        # Backup restore keeps the separate payment and credit-allocation histories linked.
        backup=page.evaluate("""async(invoiceId)=>{const db=await import('./src/db.js'),model=await import('./src/model.js'),backup=await import('./src/backup.js'),id=localStorage.getItem('invoicepico_active'),workspace=await db.readWorkspace(id),cipher=await backup.encryptBackup(workspace,'B43-long-browser-acceptance'),restored=await backup.decryptBackup(cipher,'B43-long-browser-acceptance'),invoice=restored.documents.find(doc=>doc.id===invoiceId),summary=model.calculateInvoiceFinancialSummary(invoice,restored.paymentLedger,restored.creditAllocations,restored.documents,restored.id);return {workspaceRemapped:id!==restored.id,payments:restored.paymentLedger.filter(e=>e.invoiceId===invoiceId).length,allocations:restored.creditAllocations.filter(e=>e.invoiceId===invoiceId).length,credit:summary.creditAppliedMinorUnits,outstanding:summary.outstandingMinorUnits,linked:restored.documents.some(doc=>doc.kind==='credit'&&doc.sourceInvoiceId===invoiceId)}}""",invoice_id)
        assert backup=={'workspaceRemapped':True,'payments':1,'allocations':2,'credit':0,'outstanding':75000,'linked':True},(plan,backup)
        # Generate the actual issued snapshot PDF and independently search its text.
        pdf_data=page.evaluate("""async(creditId)=>{const db=await import('./src/db.js'),{generatePdf}=await import('./src/pdf.js'),workspace=await db.readWorkspace(localStorage.getItem('invoicepico_active')),doc=workspace.documents.find(item=>item.id===creditId),output=doc.creditNoteSnapshot,blob=await generatePdf(output,output.sellerSnapshot,workspace.plan,'en-GB',workspace.settings),bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));return {number:output.number,source:output.sourceInvoiceNumber,reason:output.creditReason,pdf:btoa(binary),paymentRef:output.paymentReference?.value||''}}""",credit_id)
        document=fitz.open(stream=base64.b64decode(pdf_data['pdf']),filetype='pdf');text=' '.join(document[0].get_text().split())
        for value in (pdf_data['number'],pdf_data['source'],'Agreed price correction','€300.00'):
            assert value in text,(plan,value,text)
            assert document[0].search_for(value),(plan,value,'PDF text not searchable')
        assert not pdf_data['paymentRef'] and 'IBAN:' not in text,(plan,'credit note has payment instruction')
        assert document.page_count>=1,(plan,'no PDF page')
        assert not errors,(plan,errors)
        print(f'PASS {plan}: partial payment, linked partial credit, issue, application, reversal, reload, backup restore, searchable PDF, 23 locales, {len(WIDTHS)} widths')
        context.close()
    browser.close()

