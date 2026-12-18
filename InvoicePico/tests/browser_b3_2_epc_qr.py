"""B.3.2 browser acceptance: editor QR, persistence, responsiveness, and independent PDF decoding."""
import base64
import os
from pathlib import Path
from tempfile import gettempdir
import cv2
import fitz
import numpy as np
from ux_controls import reveal_control, wait_for_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
EDGE=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
WIDTHS=[320,375,390,430,768,1024,1440,1920]

with sync_playwright() as playwright:
    options={'headless':True,'args':['--no-sandbox']}
    if os.environ.get('INVOICEPICO_BROWSER'): options['executable_path']=os.environ['INVOICEPICO_BROWSER']
    elif EDGE.exists(): options['executable_path']=str(EDGE)
    browser=playwright.chromium.launch(**options)
    context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',permissions=['clipboard-read','clipboard-write'],accept_downloads=True)
    page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until='domcontentloaded');page.evaluate("location.hash='#/signin'")
    cache_name=page.evaluate("""async()=>{await navigator.serviceWorker.ready;return (await caches.keys()).find(key=>key.startsWith('invoicepico-shell-'))||null}""")
    expected_cache=page.evaluate("async()=> 'invoicepico-shell-v'+(await import('./src/app-config.js')).INVOICEPICO_CONFIG.version")
    assert cache_name==expected_cache, f'Updated service-worker shell cache should activate: {cache_name}; expected {expected_cache}'
    cached_pdf_assets=page.evaluate("async name=>{const cache=await caches.open(name),urls=(await cache.keys()).map(request=>new URL(request.url).pathname);return ['NotoSans-Regular.ttf','NotoSans-Bold.ttf','pdf-lib-1.17.1.min.js','fontkit-1.1.1.umd.min.js'].map(asset=>[asset,urls.some(url=>url.endsWith('/'+asset))])}",cache_name)
    assert all(present for _,present in cached_pdf_assets), f'Offline PDF dependencies are missing from the shell cache: {cached_pdf_assets}'
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_selector('main#page-content')
    page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('[data-doc-field="number"]')
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI')
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('iso11649')
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
    page.wait_for_function("() => /^RF[0-9]{2}[A-Z0-9]+$/.test(document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value || '')")
    reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('125.50')
    toggle=page.locator('[data-visibility-field="epcQr"]');reveal_control(toggle).check()
    wait_for_control(page,'.epc-qr-editor-preview svg')
    page.wait_for_function("() => document.querySelector('#epc-qr-preview [role=status]')?.textContent.includes('ready')")
    payload=page.locator('.epc-payload').input_value()
    assert payload.startswith('BCD\n002\n1\nSCT\n') and 'EUR157.50' in payload
    message=page.locator('[data-doc-field="sepaPaymentMessage"]')
    reveal_control(message).fill('This must not mix with an RF reference')
    assert page.locator('[data-doc-field="sepaPaymentMessage"]').input_value()=='This must not mix with an RF reference'
    assert page.locator('#epc-qr-preview').inner_text().find('Use one valid RF reference')>=0
    reveal_control(page.locator('[data-doc-field="sepaPaymentMessage"]')).fill('')
    wait_for_control(page,'.epc-qr-editor-preview svg')
    reveal_control(page.locator('[data-visibility-field="bankBarcode"]')).check()
    reveal_control(page.locator('[data-visibility-field="virtualBankBarcode"]')).check()
    wait_for_control(page,'#virtual-payment-code')
    assert page.locator('.epc-payload').input_value()==payload

    # Independent decoder reads the actual browser-rendered SVG symbol.
    qr_path=Path(gettempdir())/'invoicepico-b3-2-qr.png'
    page.locator('.epc-qr-editor-preview svg').screenshot(path=str(qr_path))
    image=cv2.imread(str(qr_path));decoded,points,_=cv2.QRCodeDetector().detectAndDecode(image)
    assert points is not None and decoded==payload, 'Independent OpenCV decoder did not recover the EPC payload from the UI QR.'

    # Render the same saved invoice through the production PDF module, then independently decode its inline QR.
    page.wait_for_timeout(900)
    context.set_offline(True)
    pdf_result=page.evaluate("""async () => {
      const {readWorkspace}=await import('./src/db.js');
      const {renderDocumentPages,pdfFromCanvases}=await import('./src/pdf.js');
      const workspace=await readWorkspace(localStorage.getItem('invoicepico_active'));
      const id=location.hash.split('/').at(-1),document=workspace.documents.find(item=>item.id===id);
      const pages=renderDocumentPages(document,document.sellerSnapshot||workspace.org,document.brandingSnapshot?.plan||workspace.plan,null,workspace.settings.locale,workspace.settings,{pdfTextOnly:true});
      const blob=await pdfFromCanvases(pages),bytes=new Uint8Array(await blob.arrayBuffer());let binary='';
      for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
      return {pageCount:pages.length,pdf:btoa(binary)};
    }""")
    context.set_offline(False)
    assert pdf_result['pageCount']==1, f'Payment QR should fit the first invoice page: {pdf_result["pageCount"]}'
    pdf_path=Path(gettempdir())/'invoicepico-b3-2.pdf';pdf_path.write_bytes(base64.b64decode(pdf_result['pdf']))
    document=fitz.open(pdf_path);assert len(document)==1
    extracted=document[0].get_text();normalized=' '.join(extracted.split())
    for required in ['INV-2026-0003','Your Studio Ltd','TOTAL DUE','IBAN: FI21 1234 5600 0007 85','RF56 1000 0000 00','Virtual payment code']:
        assert required in normalized, f'Searchable PDF text is missing {required!r}: {normalized}'
        assert document[0].search_for(required), f'PDF text search did not locate visible text {required!r}'
    found=[]
    for pdf_page in document:
        pix=pdf_page.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False)
        array=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n)
        decoded,points,_=cv2.QRCodeDetector().detectAndDecode(cv2.cvtColor(array,cv2.COLOR_RGB2BGR))
        if points is not None: found.append(decoded)
    assert payload in found, 'Independent OpenCV decoder did not recover the EPC payload from the exported PDF.'

    variants=page.evaluate("""async () => {
      const {readWorkspace}=await import('./src/db.js');
      const {renderDocumentPages}=await import('./src/pdf.js');
      const workspace=await readWorkspace(localStorage.getItem('invoicepico_active'));
      const id=location.hash.split('/').at(-1),source=workspace.documents.find(item=>item.id===id),results=[];
      for(const plan of ['simple','advanced','entrepreneur'])for(const layout of ['classic','modern','compact']){
        const document=structuredClone(source);document.brandingSnapshot={...document.brandingSnapshot,plan,layout};
        const pages=renderDocumentPages(document,document.sellerSnapshot||workspace.org,plan,null,workspace.settings.locale,workspace.settings);
        results.push({plan,layout,pages:pages.length,qrModules:pages.reduce((sum,page)=>sum+(page.__vectorQrRects?.length||0),0)});
      }
      return results;
    }""")
    assert len(variants)==9 and all(item['pages']==1 and item['qrModules']>0 for item in variants)

    # Long invoices reserve the first-page payment area and paginate overflowing invoice lines.
    fallback=page.evaluate("""async () => {
      const {readWorkspace}=await import('./src/db.js');
      const {renderDocumentPages}=await import('./src/pdf.js');
      const workspace=await readWorkspace(localStorage.getItem('invoicepico_active'));
      const id=location.hash.split('/').at(-1),source=workspace.documents.find(item=>item.id===id),document=structuredClone(source);
      document.lines=Array.from({length:24},(_,index)=>({...source.lines[0],id:`fallback-${index}`,description:`Extended service ${index+1} with detailed scope and supporting work`}));
      const pages=renderDocumentPages(document,document.sellerSnapshot||workspace.org,'entrepreneur',null,workspace.settings.locale,workspace.settings,{pdfTextOnly:true});
      return {pages:pages.length,qrPage:pages.findIndex(item=>(item.__vectorQrRects||[]).length>0),barcodePage:pages.findIndex(item=>(item.__vectorRects||[]).length>0),firstPageLineCount:pages[0]?.__pdfTextCommands?.filter(command=>command.text.startsWith('Extended service ')).length||0};
    }""")
    assert fallback['pages']>1 and fallback['qrPage']==0 and fallback['barcodePage']==0 and fallback['firstPageLineCount']<24, f'Long invoice must reserve first-page payment symbols and continue overflowing lines: {fallback}'

    # Explicit unstructured mode is saved with the document and occupies its own EPC field.
    reveal_control(page.locator('[data-visibility-field="bankBarcode"]')).uncheck()
    reveal_control(page.locator('[data-visibility-field="virtualBankBarcode"]')).uncheck()
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('none')
    reveal_control(page.locator('[data-doc-field="sepaRemittanceMode"]')).select_option('unstructured')
    reveal_control(page.locator('[data-doc-field="sepaPaymentMessage"]')).fill('Invoice INV-2026-7')
    wait_for_control(page,'.epc-qr-editor-preview svg')
    free_text_payload=page.locator('.epc-payload').input_value()
    assert free_text_payload.split('\n')[10]=='Invoice INV-2026-7'
    assert 'not a structured reference' in page.locator('#epc-qr-preview').inner_text()

    # Workspace defaults, language independence and saved visibility survive reload.
    reveal_control(page.locator('[data-interface-language]')).select_option('fi')
    page.wait_for_timeout(150)
    assert page.locator('.epc-payload').input_value()==free_text_payload
    reveal_control(page.locator('#document-language')).select_option('de')
    assert page.locator('.epc-payload').input_value()==free_text_payload
    page.reload(wait_until='domcontentloaded');wait_for_control(page,'.epc-qr-card')
    assert page.locator('[data-visibility-field="epcQr"]').is_checked()
    assert page.locator('[data-doc-field="sepaRemittanceMode"]').input_value()=='unstructured'
    assert page.locator('.epc-payload').input_value()==free_text_payload

    # Supported seller profiles and narrow/mobile widths keep the QR controls usable.
    for profile in ['FI','EE','DE','NL','SE']:
        reveal_control(page.locator('[data-payment-profile-field]')).select_option(profile)
        page.wait_for_timeout(50)
        assert page.locator('.epc-qr-editor-preview svg').count()==1
    for width in WIDTHS:
        page.set_viewport_size({'width':width,'height':1000})
        page.wait_for_timeout(40)
        dimensions=page.evaluate("({client:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,qr:document.querySelector('.epc-qr-editor-preview')?.getBoundingClientRect().width,svg:document.querySelector('.epc-qr-editor-preview svg')?.getBoundingClientRect().width})")
        assert dimensions['scroll']<=dimensions['client']+1, f'horizontal overflow at {width}px: {dimensions}'
        assert dimensions['svg']<=dimensions['qr']+1, f'QR preview clipped at {width}px: {dimensions}'
    reveal_control(page.locator('[data-action="duplicate-doc"]')).click();page.wait_for_selector('[data-doc-field="number"]')
    assert page.locator('[data-doc-field="sepaRemittanceMode"]').input_value()=='unstructured'
    assert page.locator('[data-doc-field="sepaPaymentMessage"]').input_value()=='Invoice INV-2026-7'
    assert page.locator('[data-visibility-field="epcQr"]').is_checked()
    reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
    assert page.locator('[data-visibility-field="epcQr"]').is_disabled()
    assert page.locator('[data-doc-field="sepaPaymentMessage"]').input_value()=='Invoice INV-2026-7'
    page.reload(wait_until='domcontentloaded');wait_for_control(page,'.epc-qr-card')
    assert page.locator('[data-visibility-field="epcQr"]').is_checked()
    assert page.locator('[data-doc-field="sepaPaymentMessage"]').input_value()=='Invoice INV-2026-7'
    page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#settings-form')
    default=page.locator('[name="defaultVisibility_epcQr"]');assert not default.is_checked();reveal_control(default).check()
    reveal_control(page.locator('#settings-form button[type="submit"]').first).click();page.wait_for_timeout(250)
    page.evaluate("location.hash='#/app/documents'");reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();wait_for_control(page,'[data-visibility-field="epcQr"]')
    assert page.locator('[data-visibility-field="epcQr"]').is_checked(), 'Workspace EPC QR default did not apply to a new invoice.'
    assert not errors, errors
    document.close();browser.close()
    print('B.3.2 UI/PDF QR decoded independently; offline searchable PDF export, explicit remittance, persistence, locales, profiles, and eight responsive widths passed.')
