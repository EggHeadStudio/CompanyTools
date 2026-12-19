"""B.3.1 acceptance for Finnish v4/v5 virtual and printable barcode workflows."""
import os
from pathlib import Path
from tempfile import gettempdir
from ux_controls import reveal_control, wait_for_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
EDGE=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
WIDTHS=[320,375,390,430,768,1024,1440,1920]
PAYLOAD='421123456000007850000000000000000559582243294671261225'

with sync_playwright() as playwright:
    options={'headless':True,'args':['--no-sandbox']}
    if os.environ.get('INVOICEPICO_BROWSER'): options['executable_path']=os.environ['INVOICEPICO_BROWSER']
    elif EDGE.exists(): options['executable_path']=str(EDGE)
    browser=playwright.chromium.launch(**options)
    context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',permissions=['clipboard-read','clipboard-write'])
    page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until='domcontentloaded');page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_selector('main#page-content')
    page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('[data-doc-field="number"]')
    reveal_control(page.locator('[data-doc-field="dueDate"]')).fill('2026-12-25')
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI')
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('fiDomestic')
    reference=page.locator('[data-payment-reference-field="value"]');reveal_control(reference).fill('559582243294671')
    page.wait_for_function("value => document.querySelector('#virtual-payment-code')?.value === value",arg=PAYLOAD)
    code=page.locator('#virtual-payment-code')
    assert code.input_value()==PAYLOAD and len(code.input_value())==54
    reveal_control(page.locator('[data-action="copy-virtual-payment-code"]')).click()
    page.wait_for_function("async value => (await navigator.clipboard.readText()) === value",arg=PAYLOAD)

    # Current totals and reference changes regenerate both displayed code and preview immediately.
    price=page.locator('[data-line="0"][data-lfield="price"]');reveal_control(price).fill('500')
    page.wait_for_function("value => document.querySelector('#virtual-payment-code')?.value !== value",arg=PAYLOAD)
    changed=code.input_value();assert len(changed)==54 and changed!=PAYLOAD
    reveal_control(price).fill('0');page.wait_for_function("value => document.querySelector('#virtual-payment-code')?.value === value",arg=PAYLOAD)
    reveal_control(reference).fill('868516259619897');page.wait_for_function("value => document.querySelector('#virtual-payment-code')?.value !== value",arg=PAYLOAD)
    reveal_control(reference).fill('559582243294671');page.wait_for_function("value => document.querySelector('#virtual-payment-code')?.value === value",arg=PAYLOAD)

    bank=page.locator('[data-visibility-field="bankBarcode"]');virtual=page.locator('[data-visibility-field="virtualBankBarcode"]')
    reveal_control(bank).check();reveal_control(virtual).check();page.wait_for_function("() => document.querySelector('[data-preview-page-count=editor]')?.textContent.includes('of 1')")
    page.wait_for_function("() => document.querySelector('[data-preview-canvas=editor]')?.getAttribute('aria-label')?.includes('Page 1')")
    page.wait_for_timeout(650)
    page.screenshot(path=str(Path(gettempdir())/'invoicepico-b3-1-payment-page.png'),full_page=True)

    # Export all supported layouts and inspect the same payload plus crisp vector bars/quiet zone.
    results=page.evaluate("""async payload=>{
      const {readWorkspace}=await import('./src/db.js'),{generatePdf}=await import('./src/pdf.js');
      const w=await readWorkspace(localStorage.getItem('invoicepico_active')),d=w.documents.find(item=>location.hash.endsWith(item.id));
      const original=CanvasRenderingContext2D.prototype.fillText,oldToData=HTMLCanvasElement.prototype.toDataURL,out=[];let currentText=null;
      try{for(const layout of ['classic','modern','compact']){
        const copy=structuredClone(d);copy.status='draft';copy.visibilitySnapshot=null;copy.brandingSnapshot={...copy.brandingSnapshot,plan:'entrepreneur',layout};
        const text=[],symbols=[];currentText=text;CanvasRenderingContext2D.prototype.fillText=function(value,...args){text.push(String(value));return original.call(this,value,...args)};
        HTMLCanvasElement.prototype.toDataURL=function(type,...args){if(this.__pdfTextCommands&&currentText)currentText.push(...this.__pdfTextCommands.map(command=>command.text));if(this.__vectorRects?.length){const runs=this.__vectorRects,box=this.__vectorQuietZone,x=Math.min(...runs.map(r=>r.x)),right=Math.max(...runs.map(r=>r.x+r.width)),top=Math.min(...runs.map(r=>r.y)),bottom=Math.max(...runs.map(r=>r.y+r.height));symbols.push({widthMm:(right-x)*210/1240,heightMm:(bottom-top)*297/1754,leftQuietMm:(x-box.x)*210/1240,rightQuietMm:(box.x+box.width-right)*210/1240})}return oldToData.call(this,type,...args)};
        const blobs=await generatePdf(copy,copy.sellerSnapshot||w.org,'entrepreneur',w.settings.locale||'en-GB',w.settings),pdf=await blobs.arrayBuffer(),raw=new TextDecoder('latin1').decode(pdf);
        out.push({layout,size:pdf.byteLength,pages:(await PDFLib.PDFDocument.load(pdf)).getPageCount(),hasVirtualCode:text.includes(payload),hasVectorBars:symbols.length>0,hasQuietZone:!!symbols[0]&&symbols[0].leftQuietMm>0&&symbols[0].rightQuietMm>0,dimensions:symbols[0]});
      }}finally{CanvasRenderingContext2D.prototype.fillText=original;HTMLCanvasElement.prototype.toDataURL=oldToData}
      return out;
    }""",PAYLOAD)
    for result in results:
        assert result['size']>1000 and result['pages']==1,f"{result['layout']} payment codes should fit the first invoice page: {result}"
        assert result['hasVirtualCode'] and result['hasVectorBars'] and result['hasQuietZone'],f"{result['layout']} omitted virtual data or vector barcode"
        dims=result['dimensions'];assert dims and abs(dims['widthMm']-92.7)<0.2 and abs(dims['heightMm']-11.5)<0.1 and abs(dims['leftQuietMm']-20)<0.1 and abs(dims['rightQuietMm']-20)<0.1,f"{result['layout']} physical symbol dimensions or quiet zones are incorrect: {dims}"

    # Visibility flags remain independent: virtual-only has no vector symbol; both hidden omit the code page.
    reveal_control(bank).uncheck();page.wait_for_timeout(650)
    state=page.evaluate("""async()=>{const {readWorkspace}=await import('./src/db.js'),{generatePdf}=await import('./src/pdf.js');const w=await readWorkspace(localStorage.getItem('invoicepico_active')),d=w.documents.find(x=>location.hash.endsWith(x.id)),old=HTMLCanvasElement.prototype.toDataURL;let bars=false;HTMLCanvasElement.prototype.toDataURL=function(type,...args){bars=bars||!!this.__vectorRects?.length;return old.call(this,type,...args)};try{const b=await generatePdf(d,d.sellerSnapshot||w.org,w.plan,w.settings.locale,w.settings);return {pages:(await PDFLib.PDFDocument.load(await b.arrayBuffer())).getPageCount(),bars,virtual:d.fieldVisibility.virtualBankBarcode,bank:d.fieldVisibility.bankBarcode}}finally{HTMLCanvasElement.prototype.toDataURL=old}}""")
    assert state['pages']==1 and not state['bars'] and state['virtual'] is True and state['bank'] is False,state
    reveal_control(virtual).uncheck();page.wait_for_timeout(650)
    hidden=page.evaluate("""async()=>{const {readWorkspace}=await import('./src/db.js'),{generatePdf}=await import('./src/pdf.js');const w=await readWorkspace(localStorage.getItem('invoicepico_active')),d=w.documents.find(x=>location.hash.endsWith(x.id));const b=await generatePdf(d,d.sellerSnapshot||w.org,w.plan,w.settings.locale,w.settings);return (await PDFLib.PDFDocument.load(await b.arrayBuffer())).getPageCount()}""")
    assert hidden==1,'Hiding both options must omit the payment-code page'

    # Invalid currency and reference suppress every generated representation.
    reveal_control(page.locator('[data-doc-field="currency"]')).select_option('USD');page.wait_for_timeout(150)
    assert page.locator('#virtual-payment-code').count()==0
    reveal_control(page.locator('[data-doc-field="currency"]')).select_option('EUR')
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill('invalid')
    assert page.locator('#virtual-payment-code').count()==0

    # The workspace controls are defaults for future documents; they remain stored locally.
    page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#settings-form')
    reveal_control(page.locator('[name="defaultVisibility_bankBarcode"]')).check();reveal_control(page.locator('[name="defaultVisibility_virtualBankBarcode"]')).check()
    page.wait_for_function("() => document.querySelector('[data-preview-page-count=settings]')?.textContent.includes('of 1')")
    reveal_control(page.locator('#settings-form button[type="submit"]')).click();page.wait_for_timeout(200)
    page.evaluate("location.hash='#/app/documents'");reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();wait_for_control(page,'[data-visibility-field="bankBarcode"]')
    assert page.locator('[data-visibility-field="bankBarcode"]').is_checked()
    assert page.locator('[data-visibility-field="virtualBankBarcode"]').is_checked()

    # Issuing captures the selected visibility so later workspace defaults do not rewrite it.
    # This second draft inherits both; its barcode data stays unavailable until its own reference is entered.
    reveal_control(page.locator('[data-doc-field="dueDate"]')).fill('2026-12-25')
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI')
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('fiDomestic')
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill('559582243294671')
    page.wait_for_function("value => document.querySelector('#virtual-payment-code')?.value === value",arg=PAYLOAD)
    reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
    assert page.locator('[data-visibility-field="bankBarcode"]').is_disabled()
    assert page.locator('[data-visibility-field="virtualBankBarcode"]').is_disabled()

    overflow=[]
    reveal_control(page.locator('.finnish-payment-code-card'))
    for width in WIDTHS:
        page.set_viewport_size({'width':width,'height':950})
        result=page.evaluate('({client:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,card:document.querySelector(".finnish-payment-code-card")?.getBoundingClientRect().width})')
        if result['scroll']>result['client']+1:overflow.append((width,result))
        assert result['card'] and result['card']<=width+1,f'Barcode controls clipped at {width}px: {result}'
    assert not overflow,f'Horizontal overflow: {overflow}'

    # Verify both formats are available in every subscription preview.
    for plan in ['simple','advanced','entrepreneur']:
        page.evaluate("location.hash='#/app/billing'");page.wait_for_selector(f'[data-action="switch-demo-plan"][data-plan="{plan}"]')
        reveal_control(page.locator(f'[data-action="switch-demo-plan"][data-plan="{plan}"]')).click();page.wait_for_timeout(160)
        page.evaluate("location.hash='#/app/documents'");reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();wait_for_control(page,'.finnish-payment-code-card');reveal_control(page.locator('[data-doc-field="dueDate"]')).fill('2026-12-25')
        assert page.locator('[data-visibility-field="bankBarcode"]').count()==1
        assert page.locator('[data-visibility-field="virtualBankBarcode"]').count()==1
        reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI')
        reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('fiDomestic')
        reveal_control(page.locator('[data-payment-reference-field="value"]')).fill('559582243294671')
        page.wait_for_function("value => document.querySelector('#virtual-payment-code')?.value === value",arg=PAYLOAD)

    invoice_route=page.evaluate('location.hash')
    page.evaluate("location.hash='#/app/documents'");reveal_control(page.locator('[data-action="new-doc"][data-kind="quote"]').first).click();page.wait_for_selector('[data-doc-field="number"]')
    assert page.locator('[data-visibility-field="bankBarcode"]').count()==0
    assert page.locator('[data-visibility-field="virtualBankBarcode"]').count()==0
    page.evaluate('(route)=>location.hash=route',invoice_route);wait_for_control(page,'#virtual-payment-code')

    # The app shell, encoder and page renderer remain usable offline after activation.
    page.wait_for_function("() => !!navigator.serviceWorker?.controller",timeout=15000)
    page.wait_for_timeout(650)
    page.context.set_offline(True)
    page.reload(wait_until='domcontentloaded');wait_for_control(page,'#virtual-payment-code')
    assert page.locator('#virtual-payment-code').input_value()==PAYLOAD
    page.context.set_offline(False)

    assert not errors,f'Browser errors: {errors}'
    print(f'B.3.1 browser acceptance PASS: v4 virtual code, independent print/virtual visibility, immediate recalculation, clipboard, preview paging, PDF vectors in all layouts, settings defaults, issued locks, all tiers, widths {WIDTHS}.')
    browser.close()
