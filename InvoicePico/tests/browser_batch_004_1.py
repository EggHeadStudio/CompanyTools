"""Batch 004.1 browser regression check.
Start from InvoicePico/: python -m http.server 8766 --directory ..
Then run: python tests/browser_batch_004_1.py
"""
import os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
EDGE=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
errors=[]
with sync_playwright() as p:
    options={'headless':True,'args':['--no-sandbox']}
    if os.environ.get('INVOICEPICO_BROWSER'):
        options['executable_path']=os.environ['INVOICEPICO_BROWSER']
    elif EDGE.exists():
        options['executable_path']=str(EDGE)
    browser=p.chromium.launch(**options)
    context=browser.new_context(viewport={'width':1440,'height':1000},accept_downloads=True,reduced_motion='reduce')
    page=context.new_page()
    page.on('pageerror',lambda error: errors.append(str(error)))
    page.goto(BASE,wait_until='networkidle')
    reveal_control(page.locator('a[href="#/signin"]').first).click()
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click()
    page.wait_for_timeout(400)
    language=page.locator('[data-interface-language]').first
    dashboard_labels=page.evaluate("async()=>{const m=await import('./src/i18n.js');return {fi:m.t('Dashboard','fi'),uk:m.t('Dashboard','uk')}}")
    reveal_control(language).select_option('fi')
    assert dashboard_labels['fi'] in '\n'.join(page.locator('.sidebar-nav').all_inner_texts())
    reveal_control(language).select_option('uk')
    assert dashboard_labels['uk'] in '\n'.join(page.locator('.sidebar-nav').all_inner_texts())
    reveal_control(language).select_option('en')
    page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
    page.wait_for_timeout(350)
    doc_id=page.evaluate("location.hash.split('/').pop()")
    reveal_control(page.locator('[data-client-field="name"]')).fill('Current Customer')
    reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Consulting')
    reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('100')
    reveal_control(page.locator('[data-line="0"][data-lfield="taxRate"]')).fill('25')
    page.wait_for_timeout(400)
    total_before=page.locator('#editor-totals').inner_text()
    reveal_control(page.locator('[data-action="go-scan"]')).click()
    reveal_control(page.locator('#scan-source-kind')).select_option('existing-invoice')
    reveal_control(page.locator('#scan-text')).fill('FROM:\nSupplier Ltd\nSupplier Road 4\nsales@supplier.example\nBILL TO:\nCustomer Oy\nBuyer Avenue 8\nhello@customer.example\nVAT ID: FI12345678')
    reveal_control(page.locator('[data-action="parse-scan"]')).click()
    reveal_control(page.locator('#scan-party')).select_option('buyer')
    reveal_control(page.locator('[data-action="reparse-scan-party"]')).click()
    reveal_control(page.locator('[data-action="apply-scan-to-document"]')).click()
    reveal_control(page.locator('[data-action="scan-apply-blank"]')).click()
    page.wait_for_timeout(300)
    assert page.url.endswith(doc_id)
    assert page.locator('[data-client-field="name"]').input_value()=='Current Customer'
    assert page.locator('[data-client-field="email"]').input_value()=='hello@customer.example'
    assert page.locator('#editor-totals').inner_text()==total_before
    reveal_control(page.locator('[data-signature-field="enabled"]')).check()
    canvas=page.locator('.signature-canvas')
    box=canvas.bounding_box()
    page.mouse.move(box['x']+30,box['y']+70)
    page.mouse.down()
    page.mouse.move(box['x']+130,box['y']+35,steps=10)
    page.mouse.move(box['x']+230,box['y']+60,steps=10)
    page.mouse.up()
    page.wait_for_timeout(150)
    assert page.locator('.signature-live-preview path').count()==1
    reveal_control(page.locator('[data-action="signature-undo"]')).click()
    page.wait_for_timeout(250)
    assert page.locator('.signature-live-preview path').count()==0
    box=canvas.bounding_box()
    page.mouse.move(box['x']+30,box['y']+65)
    page.mouse.down()
    page.mouse.move(box['x']+120,box['y']+30,steps=8)
    page.mouse.up()
    page.wait_for_timeout(250)
    page.reload(wait_until='networkidle')
    page.wait_for_timeout(350)
    assert page.locator('.signature-live-preview path').count()==1
    for width in [320,375,390,430,768,1024,1440]:
        page.set_viewport_size({'width':width,'height':900})
        page.wait_for_timeout(80)
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),f'editor overflows at {width}px'
    reveal_control(page.locator('[data-action="go-scan"]')).click()
    for width in [320,375,390,430,768,1024,1440]:
        page.set_viewport_size({'width':width,'height':900})
        page.wait_for_timeout(80)
        assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),f'scan view overflows at {width}px'
    assert not errors,errors
    print({'ocrExistingInvoicePartySelection':True,'existingNamePreserved':True,'financeUnchanged':True,'signatureDrawUndo':True,'testedWidths':[320,375,390,430,768,1024,1440],'pageErrors':errors})
    context.close()
    browser.close()
