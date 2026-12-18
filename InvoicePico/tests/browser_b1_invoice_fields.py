"""B.1 browser acceptance for references, visibility, profiles and PDF layouts."""
import base64
import os
from pathlib import Path
from tempfile import gettempdir
from ux_controls import reveal_control, wait_for_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
EDGE=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
LOCALES=['en','fi','et','sv','nb','da','de','es','tr','fr','it','nl','pl','pt-PT','pt-BR','uk','cs','sk','hu','ro','el','lt','lv']
WIDTHS=[320,375,390,430,768,1024,1440,1920]


def launch_options():
    options={'headless':True,'args':['--no-sandbox']}
    if os.environ.get('INVOICEPICO_BROWSER'): options['executable_path']=os.environ['INVOICEPICO_BROWSER']
    elif EDGE.exists(): options['executable_path']=str(EDGE)
    return options

with sync_playwright() as playwright:
    browser=playwright.chromium.launch(**launch_options())
    context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce')
    page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until='domcontentloaded');page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click()
    page.wait_for_selector('main#page-content')
    page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
    page.wait_for_selector('[data-doc-field="number"]')
    route=page.evaluate('location.hash')
    reveal_control(page.locator('[data-client-field="name"]')).fill('B1 Client Ltd')
    reveal_control(page.locator('[data-client-field="email"]')).fill('customer@example.test')
    reveal_control(page.locator('[data-client-field="phone"]')).fill('+358401234567')
    reveal_control(page.locator('[data-doc-field="reference"]')).fill('PO-12345678')
    reveal_control(page.locator('[data-doc-field="terms"]')).fill('Payment due within 14 days')
    reveal_control(page.locator('[data-doc-field="notes"]')).fill('Visible delivery note')
    reveal_control(page.locator('[data-doc-field="additionalInfo"]')).fill('Additional B1 detail')
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('unstructured')
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill('BANK MATCH 65463')
    reveal_control(page.locator('[data-doc-field="documentLanguage"]')).select_option('de')
    reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('B1 professional service')
    reveal_control(page.locator('[data-line="0"][data-lfield="quantity"]')).fill('1')
    reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('100')
    reveal_control(page.locator('[data-line="0"][data-lfield="taxRate"]')).fill('25.5')
    reveal_control(page.locator('[data-visibility-field="sellerPhone"]')).uncheck()
    reveal_control(page.locator('[data-visibility-field="sellerEmail"]')).uncheck()
    reveal_control(page.locator('[data-visibility-field="customerEmail"]')).uncheck()
    reveal_control(page.locator('[data-visibility-field="customerPhone"]')).uncheck()
    reveal_control(page.locator('[data-visibility-field="notes"]')).uncheck()
    page.wait_for_timeout(650)

    preview=page.locator('[data-preview-canvas="editor"]')
    preview_label=preview.get_attribute('aria-label')
    assert 'PO-12345678' in preview_label, 'Customer reference / purchase order is missing in live preview accessibility text'
    assert 'BANK MATCH 65463' in preview_label, 'Payment reference is missing in live preview accessibility text'
    assert page.locator('[data-doc-field="terms"]').input_value()=='Payment due within 14 days', 'Payment terms acquired unwanted appended text'
    reveal_control(page.locator('[data-visibility-field="customerReference"]')).uncheck()
    assert 'PO-12345678' not in preview.get_attribute('aria-label'), 'Hidden customer reference remains in preview accessibility text'
    reveal_control(page.locator('[data-visibility-field="customerReference"]')).check()
    reveal_control(page.locator('[data-visibility-field="paymentReference"]')).uncheck()
    assert 'BANK MATCH 65463' not in preview.get_attribute('aria-label'), 'Hidden payment reference remains in preview accessibility text'
    reveal_control(page.locator('[data-visibility-field="paymentReference"]')).check()
    reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
    page.wait_for_timeout(250)
    assert page.locator('[data-visibility-field="sellerPhone"]').is_disabled(), 'Issued document visibility settings are not locked'
    assert page.evaluate('location.hash')==route, 'Editing unexpectedly changed the route'
    page.wait_for_timeout(650)
    page.reload(wait_until='domcontentloaded');page.wait_for_selector('[data-doc-field="number"]')
    assert page.locator('[data-doc-field="reference"]').input_value()=='PO-12345678'
    assert page.locator('[data-payment-reference-field="value"]').input_value()=='BANK MATCH 65463'
    assert page.locator('[data-doc-field="terms"]').input_value()=='Payment due within 14 days'
    assert page.locator('[data-doc-field="documentLanguage"]').input_value()=='de'
    assert 'PO-12345678' in page.locator('[data-preview-canvas="editor"]').get_attribute('aria-label')
    assert page.locator('[data-action="generate-payment-reference"]').count()==0, 'A payment-reference generator is exposed for an unstructured value'
    assert not page.locator('.payment-reference-card').get_by_text('Barcode',exact=False).count(), 'Unimplemented payment barcode option is exposed'

    pdf=page.evaluate("""async()=>{
      const {readWorkspace}=await import('./src/db.js'),{generatePdf}=await import('./src/pdf.js');
      const ws=await readWorkspace(localStorage.getItem('invoicepico_active')),doc=ws.documents.find(item=>location.hash.endsWith(item.id));
      if(!doc)throw new Error('Current invoice missing from local storage');
      const original=CanvasRenderingContext2D.prototype.fillText,originalData=HTMLCanvasElement.prototype.toDataURL,results=[],captures=[];let captureNext=false,currentTexts=null;
      HTMLCanvasElement.prototype.toDataURL=function(type,...args){if(this.__pdfTextCommands&&currentTexts)currentTexts.push(...this.__pdfTextCommands.map(command=>command.text));if(type==='image/jpeg'&&captureNext){captureNext=false;captures.push(originalData.call(this,'image/png'))}return originalData.call(this,type,...args)};
      try{for(const layout of ['classic','modern','compact']){
        const copy=structuredClone(doc);copy.status='draft';copy.visibilitySnapshot=null;copy.brandingSnapshot={...copy.brandingSnapshot,plan:'entrepreneur',layout};
        const texts=[];currentTexts=texts;CanvasRenderingContext2D.prototype.fillText=function(value,...args){texts.push(String(value));return original.call(this,value,...args)};
        captureNext=true;
        const blob=await generatePdf(copy,copy.sellerSnapshot||ws.org,'entrepreneur',ws.settings.locale||'en-GB',ws.settings);
        const hidden=structuredClone(copy);hidden.fieldVisibility={...hidden.fieldVisibility,customerReference:false,paymentReference:false};const hiddenTexts=[];currentTexts=hiddenTexts;CanvasRenderingContext2D.prototype.fillText=function(value,...args){hiddenTexts.push(String(value));return original.call(this,value,...args)};await generatePdf(hidden,hidden.sellerSnapshot||ws.org,'entrepreneur',ws.settings.locale||'en-GB',ws.settings);
        results.push({layout,size:blob.size,texts,hiddenTexts});
      }}finally{CanvasRenderingContext2D.prototype.fillText=original;HTMLCanvasElement.prototype.toDataURL=originalData}
      return {total:(await import('./src/model.js')).calculateDocument(doc).total,results,captures};
    }""")
    assert abs(pdf['total']-125.5)<0.001, f"Invoice total changed: {pdf['total']}"
    pdf_captures=Path(gettempdir())/'invoicepico-b1-pdf';pdf_captures.mkdir(exist_ok=True)
    for layout,data in zip(['classic','modern','compact'],pdf['captures']):
        Path(pdf_captures/f'{layout}.png').write_bytes(base64.b64decode(data.split(',',1)[1]))
    for result in pdf['results']:
        text=' '.join(result['texts'])
        assert result['size']>1000,f"{result['layout']} PDF is unexpectedly empty"
        assert 'PO-12345678' in text,f"{result['layout']} PDF omitted customer reference"
        assert 'BANK MATCH 65463' in text,f"{result['layout']} PDF omitted payment reference"
        hidden=' '.join(result['hiddenTexts'])
        assert 'PO-12345678' not in hidden,f"{result['layout']} PDF included hidden customer reference"
        assert 'BANK MATCH 65463' not in hidden,f"{result['layout']} PDF included hidden payment reference"
        assert 'customer@example.test' not in text,f"{result['layout']} PDF included hidden customer email"
        assert '+358401234567' not in text,f"{result['layout']} PDF included hidden customer phone"
        assert '+358 40 123 4567' not in text,f"{result['layout']} PDF included hidden seller phone"
        assert 'Visible delivery note' not in text,f"{result['layout']} PDF included hidden notes"
        assert 'Additional B1 detail' in text,f"{result['layout']} PDF omitted additional information"

    # Interface language changes must leave the current document route and data intact.
    selector=page.locator('[data-interface-language]').first
    for locale in LOCALES:
        reveal_control(selector).select_option(locale)
        assert page.evaluate('location.hash')==route,f'Language change navigated away in {locale}'
        assert page.locator('[data-doc-field="reference"]').input_value()=='PO-12345678'
        assert page.locator('[data-payment-reference-field="value"]').input_value()=='BANK MATCH 65463',f'Language change lost payment reference in {locale}'
        assert page.locator('[data-doc-field="terms"]').input_value()=='Payment due within 14 days',f'Language change changed payment terms in {locale}'
        assert page.locator('[data-doc-field="documentLanguage"]').input_value()=='de',f'Language change reset Document Language in {locale}'
        assert not page.locator('[data-visibility-field="sellerPhone"]').is_checked(),f'Language change reset field visibility in {locale}'
        assert abs(float(page.locator('.summary-total strong').last.inner_text().replace('€','').replace(',',''))-125.5)<0.001,f'Language change changed total in {locale}'
    reveal_control(page.locator('[data-interface-language]').first).select_option('en')

    # Duplication makes a new draft and never reuses the original payment reference.
    reveal_control(page.locator('[data-action="duplicate-doc"]')).click();page.wait_for_timeout(350)
    assert page.locator('[data-doc-field="reference"]').input_value()=='PO-12345678'
    assert page.locator('[data-payment-reference-field="value"]').input_value()==''
    assert page.locator('[data-doc-field="terms"]').input_value()=='Payment due within 14 days'
    duplicate_route=page.evaluate('location.hash')

    # Workspace defaults are for new documents; the issued invoice keeps its captured appearance.
    page.evaluate("location.hash='#/app/settings'");wait_for_control(page,'[name="defaultVisibility_sellerPhone"]')
    reveal_control(page.locator('[name="defaultVisibility_sellerPhone"]')).uncheck()
    reveal_control(page.locator('[name="defaultVisibility_customerEmail"]')).uncheck()
    reveal_control(page.locator('[name="paymentProfileCountry"]')).select_option('DE')
    reveal_control(page.locator('#settings-form button[type="submit"]')).click();page.wait_for_timeout(350)
    page.evaluate("location.hash='#/app/documents'");reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('[data-doc-field="number"]')
    assert not page.locator('[data-visibility-field="sellerPhone"]').is_checked(), 'New invoice did not inherit seller-phone default'
    assert not page.locator('[data-visibility-field="customerEmail"]').is_checked(), 'New invoice did not inherit customer-email default'
    assert page.locator('[data-payment-profile-field]').input_value()=='workspace', 'New invoice should inherit the workspace profile'
    profile=reveal_control(page.locator('.payment-reference-card .helptext').first).inner_text()
    assert 'Germany' in profile, f'Automatic payment profile did not follow the saved German account/profile: {profile}'

    # Restore a workspace default and confirm the earlier issued invoice remains locked and unchanged.
    page.evaluate(f"location.hash='{route}'");page.wait_for_selector('[data-doc-field="number"]')
    assert page.locator('[data-visibility-field="sellerPhone"]').is_disabled()
    assert 'PO-12345678' in page.locator('[data-preview-canvas="editor"]').get_attribute('aria-label')

    page.screenshot(path=str(Path(gettempdir())/'invoicepico-b1-desktop.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(80)
    page.screenshot(path=str(Path(gettempdir())/'invoicepico-b1-mobile.png'),full_page=True)
    overflow=[]
    for width in WIDTHS:
        page.set_viewport_size({'width':width,'height':950});page.wait_for_timeout(50)
        sizes=page.evaluate('({client:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth})')
        overflow.append((width,sizes['client'],sizes['scroll']))
    assert all(scroll<=client+1 for _,client,scroll in overflow),f'Responsive overflow detected: {overflow}'
    assert not errors,f'Browser errors: {errors}'
    print(f'B.1 browser acceptance PASS: references, visibility, issued snapshots, settings defaults, duplication route {duplicate_route}, 23 locales, 3 PDF layouts, reload and 8 widths; visual captures in {gettempdir()}')
    browser.close()
