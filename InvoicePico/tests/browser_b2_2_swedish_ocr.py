"""B.2.2 focused browser acceptance for Swedish OCR and payment profiles."""
import os
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
WIDTHS=[320,375,390,430,768,1024,1440,1920]
LOCALES=["sv","fi","en","de"]

def ocr3_expected(base):
    body=base+str((len(base)+2)%10)
    total=0;weight=2
    for digit in reversed(body):
        value=int(digit)*weight
        total+=value-9 if value>9 else value
        weight=1 if weight==2 else 2
    return body+str((10-total%10)%10)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={"width":1440,"height":1000},accept_downloads=True)
    page=context.new_page()
    errors=[]
    page.on("pageerror",lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until="domcontentloaded")
    page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="simple"]')).click()
    page.wait_for_timeout(350)

    def open_settings():
        page.evaluate("location.hash='#/app/settings'")
        reveal_control(page.locator('#settings-form')).wait_for()

    def configure(mode,lengths=""):
        open_settings()
        reveal_control(page.locator('[name=country]')).select_option('Sweden')
        reveal_control(page.locator('[name=currency]')).select_option('SEK')
        reveal_control(page.locator('[name=paymentProfileCountry]')).select_option('SE')
        reveal_control(page.locator('[name=bankgiro]')).fill('1234567')
        reveal_control(page.locator('[name=swedishOcrMode]')).select_option(mode)
        if page.locator('[name=swedishOcrLengths]').count():
            reveal_control(page.locator('[name=swedishOcrLengths]')).fill(lengths)
        reveal_control(page.locator('#settings-form button[type=submit]')).click()
        page.wait_for_timeout(150)

    def new_invoice():
        page.evaluate("location.hash='#/app/documents'")
        reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
        reveal_control(page.locator('[data-payment-reference-field="value"]')).wait_for()
        reveal_control(page.locator('[data-payment-profile-field]')).select_option('SE')
        reveal_control(page.locator('[data-doc-field="currency"]')).select_option('SEK')
        reveal_control(page.locator('[data-client-field="name"]')).fill('Synthetic OCR Customer')
        reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Consulting service')
        reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('seOcr')

    def generate():
        reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
        page.wait_for_function("document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value.length>=2")
        return page.locator('[data-payment-reference-field="value"]').input_value()

    # Agreement labels are translated at runtime across every supported interface locale.
    configure('ocr2')
    label_values={}
    for locale in ['en','fi','et','sv','nb','da','de','es','tr','fr','it','nl','pl','pt-PT','pt-BR','uk','cs','sk','hu','ro','el','lt','lv']:
        reveal_control(page.locator('[data-interface-language]').first).select_option(locale)
        labels=page.locator('[name=swedishOcrMode] option').all_text_contents()
        assert len(labels)==5 and all('?' not in label for label in labels),f"broken OCR option text in {locale}: {labels}"
        label_values[locale]=labels[1:]
        preview_controls=page.locator('[data-action="preview-page"], [data-action="preview-zoom"]')
        control_labels=[]
        for control in preview_controls.all():
            aria=control.get_attribute('aria-label');title=control.get_attribute('title')
            assert aria and aria==title,f'Preview accessibility label missing or inconsistent in {locale}'
            if locale!='en':assert aria not in ['Previous page','Next page','Zoom out','Zoom in'],f'Preview accessibility label stayed English in {locale}'
            control_labels.append(aria)
        assert len(control_labels)==4,f'Expected page and zoom controls in {locale}: {control_labels}'
    assert len(set(tuple(v) for v in label_values.values()))==23,"agreement labels did not change across all 23 locales"
    reveal_control(page.locator('[data-interface-language]').first).select_option('en')
    for width in WIDTHS:
        page.set_viewport_size({'width':width,'height':900})
        for locale in LOCALES:
            reveal_control(page.locator('[data-interface-language]').first).select_option(locale)
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),f'settings overflow at {width}px / {locale}'
            for selector in ['[name=paymentProfileCountry]','[name=bankgiro]','[name=swedishOcrMode]','[name=swedishOcrLengths]','[data-action=reset-payment-settings]']:
                box=page.locator(selector).bounding_box()
                assert box and box['x']>=-1 and box['x']+box['width']<=width+1,f'{selector} clipped at {width}px / {locale}: {box}'
    page.set_viewport_size({'width':1440,'height':1000})
    reveal_control(page.locator('[data-interface-language]').first).select_option('en')

    # Reset cancellation preserves settings; explicit reset preserves the destination and invoices.
    page.once('dialog',lambda dialog:dialog.dismiss())
    reveal_control(page.locator('[data-action="reset-payment-settings"]')).click()
    assert page.locator('[name=swedishOcrMode]').input_value()=='ocr2'
    page.once('dialog',lambda dialog:dialog.accept())
    reveal_control(page.locator('[data-action="reset-payment-settings"]')).click()
    page.wait_for_function("document.querySelector('[name=swedishOcrMode]')?.value==='' && document.querySelector('[name=paymentProfileCountry]')?.value==='auto'")
    assert page.locator('[name=swedishOcrMode]').input_value()==''
    assert page.locator('[name=paymentProfileCountry]').input_value()=='auto'
    assert page.locator('[name=bankgiro]').input_value()=='1234567'
    configure('ocr1')

    # OCR1 can generate valid values and explicitly issue an invalid-checksum value without relabeling it valid.
    new_invoice()
    reveal_control(page.locator('[data-doc-field="documentLanguage"]')).select_option('en')
    value=generate()
    assert value.isdigit() and page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='false'
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill('12345683')
    page.once('dialog',lambda dialog:dialog.accept())
    reveal_control(page.locator('[data-doc-field="status"]')).select_option('sent')
    assert 'OCR 1 checksum is invalid' in reveal_control(page.locator('#payment-reference-status')).inner_text()
    assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='true'
    canvas=page.locator('[data-preview-canvas="editor"]')
    page.wait_for_timeout(300)
    label=canvas.get_attribute('aria-label')
    assert 'The check digit is incorrect.' in label,label
    with page.expect_download() as downloaded:
        reveal_control(page.locator('[data-action="download-pdf"]').last).click()
    pdf=downloaded.value
    assert pdf.suggested_filename.lower().endswith('.pdf')
    pdf_path=pdf.path()
    assert open(pdf_path,'rb').read(5)==b'%PDF-'
    rendered=page.evaluate('''async()=>{
      const {readWorkspace}=await import('./src/db.js'),model=await import('./src/model.js'),{generatePdf}=await import('./src/pdf.js');
      const workspace=await readWorkspace(localStorage.getItem('invoicepico_active'));
      const doc=structuredClone(workspace.documents.find(item=>location.hash.endsWith(item.id)));
      const total=model.calculateDocument(doc).total,original=CanvasRenderingContext2D.prototype.fillText,originalData=HTMLCanvasElement.prototype.toDataURL,results=[];let currentText=null;
      HTMLCanvasElement.prototype.toDataURL=function(type,...args){if(this.__pdfTextCommands&&currentText)currentText.push(...this.__pdfTextCommands.map(command=>command.text));return originalData.call(this,type,...args)};
      try{for(const layout of ['classic','modern','compact']){
        doc.brandingSnapshot={...doc.brandingSnapshot,plan:'entrepreneur',layout};const text=[];currentText=text;
        CanvasRenderingContext2D.prototype.fillText=function(value,...args){text.push(String(value));return original.call(this,value,...args)};
        const pdf=await generatePdf(doc,doc.sellerSnapshot||workspace.org,'entrepreneur',workspace.settings.locale||'en-GB',workspace.settings);
        results.push({layout,size:pdf.size,text,total:model.calculateDocument(doc).total,bankgiro:workspace.org.bankgiro});
      }}finally{CanvasRenderingContext2D.prototype.fillText=original;HTMLCanvasElement.prototype.toDataURL=originalData}
      return results;
    }''')
    for result in rendered:
        content=' '.join(result['text'])
        assert result['size']>3000 and 'INVOICE' in content and 'PAYMENT DETAILS' in content and 'Bankgiro number' in content and '12345683' in content and result['bankgiro'] in content
        assert 'invalid check digit' in content and result['total']==rendered[0]['total']

    # The issued OCR1 override and agreement snapshot survive a real reload and reopening.
    doc_href=page.locator('[data-action="download-pdf"]').last.get_attribute('data-id')
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(350)
    assert page.locator('[data-payment-reference-field="value"]').input_value()=='12345683'
    assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='true'
    assert 'OCR 1 checksum is invalid' in reveal_control(page.locator('#payment-reference-status')).inner_text()
    issued_doc_id=page.locator('[data-action="download-pdf"]').last.get_attribute('data-id')
    page.evaluate("location.hash='#/app/settings'")
    reveal_control(page.locator('[data-action="reset-payment-settings"]')).wait_for()
    page.once('dialog',lambda dialog:dialog.accept())
    reveal_control(page.locator('[data-action="reset-payment-settings"]')).click()
    page.wait_for_function("document.querySelector('[name=swedishOcrMode]')?.value==='' && document.querySelector('[name=paymentProfileCountry]')?.value==='auto'")
    assert page.locator('[name=bankgiro]').input_value()=='1234567'
    page.evaluate("id=>location.hash='#/app/doc/'+id",issued_doc_id)
    reveal_control(page.locator('[data-payment-reference-field="value"]')).wait_for()
    issued_state=page.evaluate('''async()=>{const db=await import('./src/db.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active')),doc=ws.documents.find(item=>location.hash.endsWith(item.id));return {status:doc.status,value:doc.paymentReference.value,frozen:doc.paymentReferenceFrozen,agreement:doc.paymentReferenceAgreementSnapshot?.mode,accepted:!!doc.paymentReferenceSoftOverrideAcceptedAt,bankgiro:ws.org.bankgiro}}''')
    assert issued_state=={'status':'sent','value':'12345683','frozen':True,'agreement':'ocr1','accepted':True,'bankgiro':'1234567'},issued_state

    # OCR3 inserts the length digit before Modulus 10 and rejects a manual bad length digit.
    configure('ocr3')
    new_invoice()
    ocr3=generate()
    assert 3<=len(ocr3)<=25
    assert int(ocr3[-2])==len(ocr3)%10
    assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='false'
    ocr3_min=ocr3_expected('1')
    ocr3_max=ocr3_expected('12345678901234567890123')
    assert ocr3_min=='133' and len(ocr3_max)==25
    for boundary in [ocr3_min,ocr3,ocr3_max]:
        reveal_control(page.locator('[data-payment-reference-field="value"]')).fill(boundary)
        assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='false',f'OCR3 boundary rejected: {boundary}'
    bad_length=ocr3[:-2]+str((int(ocr3[-2])+1)%10)+ocr3[-1]
    reveal_control(page.locator('[data-payment-reference-field="value"]')).fill(bad_length)
    assert page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='true'
    assert 'length digit' in reveal_control(page.locator('#payment-reference-status')).inner_text().lower()

    # OCR4 accepts two agreement lengths, generates without truncation, and per-document OCR3 override leaves defaults intact.
    configure('ocr4','8,12')
    new_invoice()
    ocr4=generate()
    assert len(ocr4) in (8,12)
    reveal_control(page.locator('[data-se-ocr-mode]')).select_option('ocr3')
    page.once('dialog',lambda dialog:dialog.accept())
    ocr3_override=generate()
    assert int(ocr3_override[-2])==len(ocr3_override)%10
    open_settings()
    assert page.locator('[name=swedishOcrLengths]').input_value().replace(' ','')=='8,12'
    assert page.locator('[name=swedishOcrMode]').input_value()=='ocr4'

    # OCR4 refuses absent agreement lengths and never truncates an allocated sequence.
    configure('ocr4','')
    new_invoice()
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
    page.wait_for_selector('.toast.error')
    assert page.locator('[data-payment-reference-field="value"]').input_value()==''
    configure('ocr4','8')
    new_invoice()
    page.evaluate("document.querySelector('.toast')?.remove()")
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
    page.wait_for_selector('.toast.error')
    assert page.locator('[data-payment-reference-field="value"]').input_value()==''

    # An incompatible profile change requires a decision and never changes the reference value.
    configure('ocr2')
    new_invoice()
    switched=generate()
    page.once('dialog',lambda dialog:dialog.dismiss())
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI')
    assert page.locator('[data-payment-reference-field="value"]').input_value()==switched
    page.once('dialog',lambda dialog:dialog.accept())
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('FI')
    assert page.locator('[data-payment-reference-field="value"]').input_value()==switched
    assert page.locator('[data-payment-reference-field="scheme"]').input_value()=='seOcr'
    reveal_control(page.locator('[data-doc-field="reference"]')).fill('PO-UNCHANGED-42')
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('SE')
    for next_profile in ['EE','NL','FI']:
        page.once('dialog',lambda dialog:dialog.accept())
        reveal_control(page.locator('[data-payment-profile-field]')).select_option(next_profile)
        assert page.locator('[data-payment-reference-field="value"]').input_value()==switched
        assert page.locator('[data-payment-reference-field="scheme"]').input_value()=='seOcr'
        assert page.locator('[data-doc-field="reference"]').input_value()=='PO-UNCHANGED-42'

    # Three tiers expose the same OCR settings and generation behavior.
    for plan in ['advanced','entrepreneur']:
        other=context.new_page()
        other.goto(BASE,wait_until='domcontentloaded')
        other.evaluate("location.hash='#/signin'")
        reveal_control(other.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click()
        other.wait_for_timeout(300)
        other.evaluate("location.hash='#/app/settings'")
        reveal_control(other.locator('#settings-form')).wait_for()
        reveal_control(other.locator('[name=country]')).select_option('Sweden')
        reveal_control(other.locator('[name=currency]')).select_option('SEK')
        reveal_control(other.locator('[name=paymentProfileCountry]')).select_option('SE')
        reveal_control(other.locator('[name=bankgiro]')).fill('1234567')
        reveal_control(other.locator('[name=swedishOcrMode]')).select_option('ocr2')
        reveal_control(other.locator('#settings-form button[type=submit]')).click()
        other.wait_for_timeout(100)
        other.evaluate("location.hash='#/app/documents'")
        reveal_control(other.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
        reveal_control(other.locator('[data-payment-profile-field]')).select_option('SE')
        reveal_control(other.locator('[data-doc-field="currency"]')).select_option('SEK')
        reveal_control(other.locator('[data-payment-reference-field="scheme"]')).select_option('seOcr')
        reveal_control(other.locator('[data-action="generate-payment-reference"]')).click()
        other.wait_for_function("document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value.length>=2")
        tier_value=other.locator('[data-payment-reference-field="value"]').input_value()
        assert other.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='false'
        invalid_value=tier_value[:-1]+str((int(tier_value[-1])+1)%10)
        reveal_control(other.locator('[data-payment-reference-field="value"]')).fill(invalid_value)
        assert other.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='true',f'OCR2 accepted an invalid check digit on {plan}'
        other.close()

    # Export and restore Swedish profile data through the encrypted backup UI (synthetic data only).
    backup_case=page.evaluate('''async()=>{
      const db=await import('./src/db.js'),model=await import('./src/model.js');
      const workspace=await db.readWorkspace(localStorage.getItem('invoicepico_active'));
      workspace.name='B2.2 Synthetic OCR Backup';workspace.org.name=workspace.name;workspace.org.country='Sweden';workspace.org.currency='SEK';workspace.org.bankgiro='1234567';
      workspace.settings.paymentProfileCountry='SE';workspace.settings.swedishOcrAgreement={mode:'ocr4',fixedLengths:[8,12]};workspace.paymentReferenceSequence=500;
      const draft=model.makeDocument(workspace,'invoice');draft.number='B22-DRAFT';draft.currency='SEK';draft.paymentProfileCountry='SE';draft.paymentReferenceAgreementOverride={mode:'ocr4',fixedLengths:[8,12]};draft.paymentReference={scheme:'seOcr',value:'12345682',unsupportedScheme:''};draft.client={...model.emptyClient(),name:'Synthetic OCR Buyer'};draft.lines=[{...model.emptyLine(),description:'Synthetic service',quantity:1,price:100,taxRate:0}];
      const issued=model.makeDocument(workspace,'invoice');issued.number='B22-ISSUED';issued.currency='SEK';issued.status='sent';issued.paymentProfileCountry='SE';issued.paymentReference={scheme:'seOcr',value:'12345682',unsupportedScheme:''};issued.paymentReferenceAgreementSnapshot={mode:'ocr2',fixedLengths:[]};issued.paymentReferenceFrozen=true;issued.client={...model.emptyClient(),name:'Synthetic OCR Buyer'};issued.lines=[{...model.emptyLine(),description:'Synthetic service',quantity:1,price:200,taxRate:0}];
      const fi=model.makeDocument(workspace,'invoice');fi.number='B22-FI';fi.paymentReference={scheme:'fiDomestic',value:'10000000003',unsupportedScheme:''};
      workspace.documents.push(draft,issued,fi);await db.writeWorkspace(workspace);return {id:workspace.id,draft:draft.id,issued:issued.id,fi:fi.id};
    }''')
    page.reload(wait_until='domcontentloaded')
    page.wait_for_timeout(250)
    page.evaluate("location.hash='#/app/backups'")
    reveal_control(page.locator('[data-form="backup-export"]')).wait_for()
    reveal_control(page.locator('[data-form="backup-export"] input[name="password"]')).fill('B22 synthetic backup passphrase')
    reveal_control(page.locator('[data-form="backup-export"] input[name="confirm"]')).fill('B22 synthetic backup passphrase')
    with page.expect_download() as exported:
        reveal_control(page.locator('[data-form="backup-export"] button[value="download"]')).click()
    backup=exported.value
    backup_path=backup.path()
    assert open(backup_path,'rb').read(1)==b'{'
    reveal_control(page.locator('#backup-file')).set_input_files(backup_path)
    reveal_control(page.locator('#backup-import-password')).fill('incorrect synthetic passphrase')
    reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click()
    page.wait_for_selector('.toast.error')
    reveal_control(page.locator('#backup-import-password')).fill('B22 synthetic backup passphrase')
    reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click()
    page.wait_for_selector('[data-action="confirm-backup-restore"]')
    if page.locator('#backup-review-ack').count():reveal_control(page.locator('#backup-review-ack')).check()
    reveal_control(page.locator('[data-action="confirm-backup-restore"]')).click()
    page.wait_for_function("location.hash==='#/app/dashboard'")
    restored=page.evaluate('''async sourceId=>{
      const db=await import('./src/db.js'),model=await import('./src/model.js');
      const all=await db.listWorkspaces(),copy=all.find(item=>item.id!==sourceId&&item.name.startsWith('B2.2 Synthetic OCR Backup'));if(!copy)return {names:all.map(item=>[item.id,item.name])};
      const draft=copy.documents.find(item=>item.number==='B22-DRAFT'),issued=copy.documents.find(item=>item.number==='B22-ISSUED'),fi=copy.documents.find(item=>item.number==='B22-FI');
      return {id:copy.id,draftId:draft?.id,bankgiro:copy.org.bankgiro,profile:copy.settings.paymentProfileCountry,agreement:copy.settings.swedishOcrAgreement,sequence:copy.paymentReferenceSequence,draft:draft&&[draft.status,draft.paymentReference.value,draft.paymentReferenceAgreementOverride?.mode,model.calculateDocument(draft).total],issued:issued&&[issued.status,issued.paymentReference.value,issued.paymentReferenceFrozen,issued.paymentReferenceAgreementSnapshot?.mode,model.calculateDocument(issued).total],fi:fi?.paymentReference?.value};
    }''',backup_case['id'])
    assert restored and restored['id']!=backup_case['id'] and restored['bankgiro']=='1234567' and restored['profile']=='SE' and restored['agreement']=={'mode':'ocr4','fixedLengths':[8,12]} and restored['sequence']>=500 and restored['draft']==['draft','12345682','ocr4',100] and restored['issued']==['sent','12345682',True,'ocr2',200] and restored['fi']=='10000000003',restored

    # The cached app shell and OCR generation remain usable offline after the backup restore.
    page.wait_for_function("navigator.serviceWorker?.controller !== null")
    page.context.set_offline(True)
    page.reload(wait_until='domcontentloaded')
    page.wait_for_selector('[data-interface-language]')
    page.evaluate("id=>location.hash='#/app/doc/'+id",restored['draftId'])
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).wait_for()
    previous=page.locator('[data-payment-reference-field="value"]').input_value()
    page.once('dialog',lambda dialog:dialog.accept())
    reveal_control(page.locator('[data-action="generate-payment-reference"]')).click()
    page.wait_for_function("value=>document.querySelector('[data-payment-reference-field=\\\"value\\\"]')?.value!==value",arg=previous)
    offline_value=page.locator('[data-payment-reference-field="value"]').input_value()
    assert offline_value.isdigit() and page.locator('[data-payment-reference-field="value"]').get_attribute('aria-invalid')=='false'
    reveal_control(page.locator('[data-interface-language]').first).select_option('sv')
    assert page.locator('[data-payment-reference-field="value"]').input_value()==offline_value
    with page.expect_download() as offline_pdf:
        reveal_control(page.locator('[data-action="download-pdf"]').last).click()
    assert open(offline_pdf.value.path(),'rb').read(5)==b'%PDF-'
    page.context.set_offline(False)

    # Preserve the existing responsive and language-switch regression coverage.
    page.evaluate("location.hash='#/app/settings'")
    page.wait_for_timeout(150)
    page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click()
    reveal_control(page.locator('[data-payment-profile-field]')).select_option('SE')
    reveal_control(page.locator('[data-doc-field="currency"]')).select_option('SEK')
    reveal_control(page.locator('[data-payment-reference-field="scheme"]')).select_option('seOcr')
    reveal_control(page.locator('[data-se-ocr-mode]')).select_option('ocr2')
    page.once('dialog',lambda dialog:dialog.accept())
    latest=generate()
    for width in WIDTHS:
        page.set_viewport_size({'width':width,'height':900})
        for locale in LOCALES:
            reveal_control(page.locator('[data-interface-language]').first).select_option(locale)
            assert page.locator('[data-payment-reference-field="value"]').input_value()==latest
            assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth'),f'horizontal overflow at {width}px / {locale}'
    assert not errors,errors
    browser.close()
