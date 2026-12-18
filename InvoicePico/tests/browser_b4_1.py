"""B.4.1 browser acceptance for quote lifecycle, conversion and receipt payment labels."""
import os
from pathlib import Path
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright, expect

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
PLANS=('simple','advanced','entrepreneur')
WIDTHS=(320,375,390,430,768,1024,1440)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    for plan in PLANS:
        context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,reduced_motion='reduce')
        page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        page.on('dialog',lambda dialog:dialog.accept())
        page.goto(BASE,wait_until='domcontentloaded');page.evaluate("location.hash='#/signin'")
        reveal_control(page.locator('[data-interface-language]')).select_option('en')
        reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click()
        page.evaluate("location.hash='#/app/documents'")
        reveal_control(page.locator('[data-action="new-doc"][data-kind="quote"]').first).click()
        reveal_control(page.locator('[data-client-field="name"]')).fill('B4.1 local client')
        reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Quote conversion service')
        reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('125')
        reveal_control(page.locator('[data-doc-field="validUntil"]')).fill('2026-12-30')
        reveal_control(page.locator('[data-doc-field="validityNotes"]')).fill('Offer subject to written approval.')
        page.wait_for_timeout(500);page.reload(wait_until='domcontentloaded');page.wait_for_selector('[data-doc-field="validUntil"]')
        assert page.locator('[data-doc-field="validUntil"]').input_value()=='2026-12-30',plan
        assert page.locator('[data-doc-field="validityNotes"]').input_value()=='Offer subject to written approval.',plan
        reveal_control(page.locator('#document-language')).select_option('en');reveal_control(page.locator('[data-interface-language]')).select_option('fi')
        assert page.locator('#document-language').input_value()=='en' and page.locator('[data-doc-field="validUntil"]').input_value()=='2026-12-30',plan
        reveal_control(page.locator('[data-interface-language]')).select_option('en')
        reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
        expect(page.locator('[data-doc-field="validUntil"]')).to_be_disabled()
        assert page.locator('[data-doc-field="validityNotes"]').get_attribute('readonly') is not None,plan
        reveal_control(page.locator('[data-doc-field="status"]')).select_option('accepted')
        with page.expect_download() as quote_download:
            reveal_control(page.locator('[data-action="download-pdf"]').first).click()
        quote_path=Path.cwd()/f'b4_1_quote_{plan}.pdf';quote_download.value.save_as(quote_path)
        quote_pdf=fitz.open(quote_path);quote_text=' '.join(quote_pdf[0].get_text().split())
        assert 'valid until' in quote_text.lower() and '30 Dec 2026' in quote_text,(plan,quote_text)
        assert 'Offer subject to written approval.' in quote_text,(plan,quote_text)
        quote_pdf.close();quote_path.unlink()
        assert page.locator('[data-action="convert-quote"]').count()==2,plan
        reveal_control(page.locator('[data-action="convert-quote"]').first).click()
        page.wait_for_function("document.querySelector('[data-doc-field=status]')?.value==='draft' && location.hash.includes('/app/doc/')")
        assert page.locator('[data-doc-field="status"]').input_value()=='draft',plan
        assert page.locator('[data-action="duplicate-doc"]').count()==1,plan
        # Source links are visible in the invoice action area and the source number appears in the document list.
        assert page.locator('.page-actions a[href*="/app/doc/"]').count()==1,plan
        assert page.locator('.page-actions a[href*="/app/doc/"]').inner_text().find('QTE-')>=0,plan
        repeated=page.evaluate("""async()=>{const id=localStorage.getItem('invoicepico_active'),hash=location.hash,invoiceId=hash.split('/').pop(),db=await import('./src/db.js');const ws=await db.readWorkspace(id),invoice=ws.documents.find(item=>item.id===invoiceId),quoteId=invoice.sourceQuoteId;const again=await db.convertQuoteToInvoice(id,quoteId),onceMore=await db.convertQuoteToInvoice(id,quoteId),after=await db.readWorkspace(id);return {same:again.invoice.id===onceMore.invoice.id,already:again.alreadyConverted&&onceMore.alreadyConverted,linkedCount:after.documents.filter(item=>item.kind==='invoice'&&item.sourceQuoteId===quoteId).length,sourceCount:(after.documents.find(item=>item.id===quoteId).convertedInvoiceIds||[]).length}}""")
        assert repeated=={'same':True,'already':True,'linkedCount':1,'sourceCount':1},(plan,repeated)
        reveal_control(page.locator('.page-actions a[href*="/app/doc/"]')).click();page.wait_for_function("location.hash.includes('/app/doc/') && document.querySelector('[data-doc-field=status]')?.value==='converted'")
        reveal_control(page.locator('[data-action="duplicate-doc"]')).click();page.wait_for_function("location.hash.includes('/app/doc/') && document.querySelector('[data-doc-field=status]')?.value==='draft'")
        duplicate=page.evaluate("""async()=>{const id=localStorage.getItem('invoicepico_active'),docId=location.hash.split('/').pop(),db=await import('./src/db.js'),ws=await db.readWorkspace(id),doc=ws.documents.find(item=>item.id===docId);return {kind:doc.kind,status:doc.status,validUntil:doc.validUntil,history:doc.quoteStatusHistory?.map(entry=>entry.status),converted:doc.convertedInvoiceIds||[],source:doc.sourceQuoteId||''}}""")
        assert duplicate['kind']=='quote' and duplicate['status']=='draft' and duplicate['validUntil'] and duplicate['history']==['draft'] and duplicate['converted']==[] and duplicate['source']=='',(plan,duplicate)
        for width in WIDTHS:
            page.set_viewport_size({'width':width,'height':900})
            page.wait_for_timeout(80)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'),(plan,width)
            assert page.locator('[data-doc-field="number"]').is_visible(),(plan,width)
        page.evaluate("location.hash='#/app/documents'")
        reveal_control(page.locator('[data-action="new-doc"][data-kind="receipt"]').first).click()
        reveal_control(page.locator('[data-client-field="name"]')).fill('Receipt customer')
        reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Paid consulting service')
        reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('75')
        reveal_control(page.locator('[data-doc-field="paymentMethod"]')).select_option('bankTransfer')
        reveal_control(page.locator('[data-doc-field="paymentMethodNote"]')).fill('BANK-REF-341')
        reveal_control(page.locator('[data-doc-field="documentLanguage"]')).select_option('en')
        page.wait_for_timeout(500)
        canvas=page.locator('#preview-host canvas[data-preview-canvas="editor"]')
        page.wait_for_function("document.querySelector('#preview-host canvas[data-preview-canvas=editor]')?.getAttribute('aria-label')?.includes('BANK-REF-341')")
        assert 'Bank transfer' in canvas.get_attribute('aria-label'),plan
        assert 'BANK-REF-341' in canvas.get_attribute('aria-label'),plan
        with page.expect_download() as download_info:
            reveal_control(page.locator('[data-action="download-pdf"]').first).click()
        downloaded=download_info.value
        pdf_path=Path.cwd()/f'b4_1_receipt_{plan}.pdf';downloaded.save_as(pdf_path)
        pdf=fitz.open(pdf_path);pdf_text=' '.join(pdf[0].get_text().split())
        assert 'Bank transfer' in pdf_text and 'BANK-REF-341' in pdf_text,(plan,pdf_text)
        pdf.close();pdf_path.unlink()
        assert not errors,(plan,errors)
        context.close()
    browser.close()
print('B.4.1 browser acceptance passed for all tiers, quote-to-invoice flow, receipt labels, and responsive widths.')
