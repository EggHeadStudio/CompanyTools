"""B.2.1 live application checks for generated payment references."""
import os
from pathlib import Path
from ux_controls import reveal_control, wait_for_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
EDGE=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
WIDTHS=[320,375,390,430,768,1024,1440,1920]
LOCALES=['en','fi','et','de']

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
    reveal_control(page.locator('[data-action="open-demo"][data-plan="simple"]')).click();page.wait_for_selector('main#page-content')
    page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('[data-doc-field="number"]')
    route=page.evaluate('location.hash')
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI')
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('fiDomestic')
    wait_for_control(page,'[data-action="generate-payment-reference"]')
    assert page.locator('[data-action="generate-payment-reference"]').count()==1,'FI generation action was not enabled after selecting its scheme'
    before_total=page.locator('.summary-total strong').last.inner_text()
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
    page.wait_for_function("document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value.length > 0")
    fi=page.locator('[data-payment-reference-field="value"]').input_value()
    assert len(fi)>=11 and fi.isdigit(),f'Generated FI reference is malformed: {fi}'
    assert 'valid' in page.locator('#payment-reference-status').inner_text().lower(), 'Generated FI reference was not validated'
    page.wait_for_function("arg => document.querySelector('[data-preview-canvas=\"editor\"]')?.getAttribute('aria-label')?.replaceAll(' ','').includes(arg)", arg=fi.replace(' ','') )
    assert fi.replace(' ','') in page.locator('[data-preview-canvas=editor]').get_attribute('aria-label').replace(' ','')
    assert page.locator('.summary-total strong').last.inner_text()==before_total,'Reference generation changed invoice totals'

    # Invalid manual entry stays visible and blocks issue.
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill('12345A')
    assert page.locator('[data-payment-reference-field="value"]').input_value()=='12345A'
    assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='true'
    overlong='1234567890'*3
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill(overlong)
    assert page.locator('[data-payment-reference-field="value"]').input_value()==overlong,'Overlong reference input was silently truncated'
    assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='true'
    reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
    assert page.locator('[data-doc-field="status"]').input_value()=='draft','An invalid reference was allowed to issue'
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill(fi)
    reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
    page.wait_for_function("async()=>{const db=await import('./src/db.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active'));return w.documents.find(d=>location.hash.endsWith(d.id))?.status==='sent'}")
    assert not page.locator('[data-payment-reference-field="value"]').is_editable(),'Issued reference input was not frozen'
    assert page.locator('[data-action="generate-payment-reference"]:enabled').count()==0,'Issued reference retained an enabled generation action'
    page.wait_for_timeout(250);page.reload(wait_until='domcontentloaded');page.wait_for_selector('[data-doc-field="number"]')
    assert page.locator('[data-payment-reference-field="value"]').input_value()==fi,'Issued reference changed after reload'
    reveal_control(page.locator('[data-action="duplicate-doc"]')).click();page.wait_for_selector('[data-doc-field="number"]')
    assert page.locator('[data-payment-reference-field="value"]').input_value()=='','Duplicate inherited original payment reference'
    assert page.locator('[data-doc-field="status"]').input_value()=='draft'

    # EE and RF UI generation are available in the correct payment profiles.
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('EE')
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('eeDomestic')
    wait_for_control(page,'[data-action="generate-payment-reference"]')
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
    ee=page.locator('[data-payment-reference-field="value"]').input_value()
    page.wait_for_function("() => /^[0-9]{2,20}$/.test(document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value || '')")
    ee=page.locator('[data-payment-reference-field="value"]').input_value()
    assert ee.isdigit() and len(ee)>=10 and 'valid' in page.locator('#payment-reference-status').inner_text().lower(),f'EE reference did not validate: {ee}'
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('DE')
    assert page.locator('[data-payment-reference-field="scheme"] option[value="fiDomestic"]').count()==0,'DE profile exposed Finnish domestic references'
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('iso11649')
    wait_for_control(page,'[data-action="generate-payment-reference"]')
    page.once('dialog',lambda dialog:dialog.accept())
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
    page.wait_for_function("() => /^RF/.test(document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value || '')")
    rf=page.locator('[data-payment-reference-field="value"]').input_value()
    assert rf.startswith('RF') and 'valid' in page.locator('#payment-reference-status').inner_text().lower(),f'RF reference did not validate: {rf}'
    page.wait_for_function("arg => document.querySelector('[data-preview-canvas=\"editor\"]')?.getAttribute('aria-label')?.replaceAll(' ','').includes(arg)", arg=rf.replace(' ','') )
    assert rf.replace(' ','') in page.locator('[data-preview-canvas=editor]').get_attribute('aria-label').replace(' ','')
    visibility=page.locator('[data-visibility-field="paymentReference"]')
    reveal_control(visibility).uncheck();page.wait_for_function("arg => !document.querySelector('[data-preview-canvas=\"editor\"]')?.getAttribute('aria-label')?.replaceAll(' ','').includes(arg)",arg=rf.replace(' ',''));assert rf.replace(' ','') not in page.locator('[data-preview-canvas=editor]').get_attribute('aria-label').replace(' ',''),'Hidden RF reference remained in the live preview accessibility text'
    reveal_control(visibility).check();page.wait_for_function("arg => document.querySelector('[data-preview-canvas=\"editor\"]')?.getAttribute('aria-label')?.replaceAll(' ','').includes(arg)", arg=rf.replace(' ','') )
    assert rf.replace(' ','') in page.locator('[data-preview-canvas=editor]').get_attribute('aria-label').replace(' ','')

    # Language changes keep the document route, data, and calculations.
    total=page.locator('.summary-total strong').last.inner_text()
    for locale in LOCALES:
        reveal_control(page.locator('[data-interface-language]').first).select_option(locale)
        assert page.evaluate('location.hash')==route or page.evaluate('location.hash').startswith('#/app/doc/'),'Language change navigated away from the editor'
        assert page.locator('[data-payment-reference-field="value"]').input_value()==rf
        assert page.locator('.summary-total strong').last.inner_text()==total
        assert page.locator('[data-payment-reference-field="scheme"]').input_value()=='iso11649'

    # PDF output includes the formatted reference in each existing layout.
    pdf=page.evaluate("""async()=>{
      const {generatePdf}=await import('./src/pdf.js'),{readWorkspace}=await import('./src/db.js'),workspace=await readWorkspace(localStorage.getItem('invoicepico_active')),doc=structuredClone(workspace.documents.find(item=>location.hash.endsWith(item.id)));
      const original=CanvasRenderingContext2D.prototype.fillText,originalData=HTMLCanvasElement.prototype.toDataURL,results=[];let currentTexts=null;
      HTMLCanvasElement.prototype.toDataURL=function(type,...args){if(this.__pdfTextCommands&&currentTexts)currentTexts.push(...this.__pdfTextCommands.map(command=>command.text));return originalData.call(this,type,...args)};
      try{for(const layout of ['classic','modern','compact']){
        doc.brandingSnapshot={...doc.brandingSnapshot,plan:'entrepreneur',layout};
        const texts=[];currentTexts=texts;CanvasRenderingContext2D.prototype.fillText=function(value,...args){texts.push(String(value));return original.call(this,value,...args)};
        const blob=await generatePdf(doc,doc.sellerSnapshot||workspace.org,'entrepreneur',workspace.settings.locale||'en-GB',workspace.settings);
        const hidden=structuredClone(doc);hidden.fieldVisibility={...hidden.fieldVisibility,paymentReference:false};const hiddenTexts=[];currentTexts=hiddenTexts;CanvasRenderingContext2D.prototype.fillText=function(value,...args){hiddenTexts.push(String(value));return original.call(this,value,...args)};
        await generatePdf(hidden,hidden.sellerSnapshot||workspace.org,'entrepreneur',workspace.settings.locale||'en-GB',workspace.settings);
        results.push({layout,size:blob.size,texts,hiddenTexts});
      }}finally{CanvasRenderingContext2D.prototype.fillText=original;HTMLCanvasElement.prototype.toDataURL=originalData}
      return results;
    }""")
    for result in pdf:
        output=' '.join(result['texts']).replace(' ','')
        assert result['size']>1000,f"{result['layout']} PDF is empty"
        assert rf.replace(' ','') in output,f"{result['layout']} PDF omitted the RF reference"
        assert rf.replace(' ','') not in ' '.join(result['hiddenTexts']).replace(' ',''),f"{result['layout']} PDF included a hidden RF reference"

    # Check all requested viewport widths without horizontal page overflow.
    overflow=[]
    for width in WIDTHS:
        page.set_viewport_size({'width':width,'height':950})
        # Measure settled font/native-control layout, as in the visual matrix.
        # Preserve the original viewport/card bounds and one-pixel tolerance.
        page.evaluate('()=>document.fonts.ready')
        page.wait_for_timeout(120)
        page.evaluate("()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve)))")
        result=page.evaluate('({client:document.documentElement.clientWidth,scroll:document.documentElement.scrollWidth,card:document.querySelector(".payment-reference-card")?.getBoundingClientRect().width})')
        if result['scroll']>result['client']+1:overflow.append((width,result))
        assert result['card'] and result['card']<=width+1,f'Payment-reference card clipped at {width}px: {result}'
    assert not overflow,f'Horizontal overflow: {overflow}'
    # All three plans expose the same verified FI generator.
    for plan in ['advanced','entrepreneur']:
        page.evaluate("location.hash='#/app/billing'");page.wait_for_selector(f'[data-action="switch-demo-plan"][data-plan="{plan}"]')
        reveal_control(page.locator(f'[data-action="switch-demo-plan"][data-plan="{plan}"]')).click();page.wait_for_timeout(160)
        page.evaluate("location.hash='#/app/documents'");reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('[data-doc-field="number"]')
        reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI');reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('fiDomestic');wait_for_control(page,'[data-action="generate-payment-reference"]')
        reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
        page.wait_for_function("() => /^[0-9]{4,20}$/.test(document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value || '')")
        tier_doc=page.evaluate("""async()=>{const {readWorkspace}=await import('./src/db.js'),w=await readWorkspace(localStorage.getItem('invoicepico_active'));return w.documents.find(d=>location.hash.endsWith(d.id))}""")
        assert tier_doc['brandingSnapshot']['plan']==plan,f'{plan} tier did not create its document'
    # Concurrent allocations use one serialized IndexedDB reservation per workspace.
    concurrent=page.evaluate("""async()=>{
      const {readWorkspace,writeWorkspace,reservePaymentReference}=await import('./src/db.js'),{makeDocument}=await import('./src/model.js');
      const id=localStorage.getItem('invoicepico_active'),workspace=await readWorkspace(id),first=makeDocument(workspace,'invoice');workspace.documents.push(first);
      const second=makeDocument(workspace,'invoice');workspace.documents.push(second);const third=makeDocument(workspace,'invoice');workspace.documents.push(third);await writeWorkspace(workspace);
      const [a,b]=await Promise.all([reservePaymentReference(id,first.id,'fiDomestic'),reservePaymentReference(id,second.id,'fiDomestic')]);
      await writeWorkspace(workspace);const restored=await readWorkspace(id),c=await reservePaymentReference(id,third.id,'fiDomestic');
      return {a:a.value,b:b.value,c:c.value,sequenceA:a.sequence,sequenceB:b.sequence,sequenceC:c.sequence,afterStaleWrite:restored.paymentReferenceSequence};
    }""")
    assert len({concurrent['a'],concurrent['b'],concurrent['c']})==3 and len({concurrent['sequenceA'],concurrent['sequenceB'],concurrent['sequenceC']})==3,f'Concurrent payment-reference reservations collided: {concurrent}'
    assert concurrent['afterStaleWrite']>=max(concurrent['sequenceA'],concurrent['sequenceB']) and concurrent['sequenceC']>concurrent['afterStaleWrite'],f'A stale save rolled the reference sequence back: {concurrent}'
    assert not errors,f'Browser errors: {errors}'
    print(f'B.2.1 browser acceptance PASS: FI, EE and RF workflows; issue lock, duplicate clearing, language switching, all three PDF layouts, all plans and concurrent allocations; widths {WIDTHS}; references {fi}, {ee}, {rf}.')
    browser.close()
