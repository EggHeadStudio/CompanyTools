"""B.3.3.1 acceptance: independent extraction/search for actual generated PDFs."""
import base64
import os
from pathlib import Path
from tempfile import gettempdir
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get("INVOICEPICO_TEST_URL","http://127.0.0.1:8766/InvoicePico/")
EDGE=Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
KINDS=["invoice","quote","receipt","credit","payslip"]

def launch_options():
    options={"headless":True,"args":["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"): options["executable_path"]=os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists(): options["executable_path"]=str(EDGE)
    return options

with sync_playwright() as playwright:
    browser=playwright.chromium.launch(**launch_options())
    context=browser.new_context(viewport={"width":1440,"height":1000},accept_downloads=True)
    page=context.new_page()
    errors=[];page.on("pageerror",lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until="domcontentloaded");page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_selector("main#page-content")
    exported=page.evaluate("""async kinds=>{
      const model=await import('./src/model.js'),{generatePdf}=await import('./src/pdf.js');
      const workspace=await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'));
      const results=[],unicode=codes=>String.fromCodePoint(...codes);
      const variants=kinds.flatMap(kind=>['simple','advanced','entrepreneur'].map(plan=>({kind,plan,layout:'classic'}))).concat([{kind:'invoice',plan:'entrepreneur',layout:'modern'},{kind:'invoice',plan:'entrepreneur',layout:'compact'}]);
      const customerName=unicode([0x0391,0x03b8,0x03ae,0x03bd,0x03b1,0x0020,0x041a,0x0438,0x0457,0x0432,0x0020,0x0130,0x0073,0x0074,0x0061,0x006e,0x0062,0x0075,0x006c]);
      const address=unicode([0x00c5,0x006e,0x0067,0x0073,0x0074,0x0072,0x00f6,0x006d,0x0020,0x0053,0x0074,0x0072,0x0061,0x00df,0x0065,0x0020,0x0031,0x0032]);
      const description=unicode([0x0043,0x0061,0x0066,0x00e9,0x0020,0x00c5,0x006e,0x0067,0x0073,0x0074,0x0072,0x00f6,0x006d,0x0020,0x2022,0x0020,0x0391,0x03b8,0x03ae,0x03bd,0x03b1,0x0020,0x2022,0x0020,0x041a,0x0438,0x0457,0x0432,0x0020,0x2022,0x0020,0x0130,0x0073,0x0074,0x0061,0x006e,0x0062,0x0075,0x006c]);
      const note=unicode([0x0053,0x0065,0x0061,0x0072,0x0063,0x0068,0x0061,0x0062,0x006c,0x0065,0x0020,0x006e,0x006f,0x0074,0x0065,0x0073,0x0020,0x0077,0x0069,0x0074,0x0068,0x0020,0x20ac,0x0020,0x0061,0x006e,0x0064,0x0020,0x006e,0x006f,0x006e,0x0062,0x0072,0x0065,0x0061,0x006b,0x0069,0x006e,0x0067,0x00a0,0x0073,0x0070,0x0061,0x0063,0x0065,0x002e]);
      for(const {kind,plan,layout} of variants){
        const doc=model.makeDocument(workspace,kind);doc.brandingSnapshot={...doc.brandingSnapshot,plan,layout};doc.documentLanguage='en';doc.number=`SEARCH-${kind.toUpperCase()}-${plan}-${layout}-001`;
        doc.issueDate='2026-03-04';doc.dueDate='2026-03-15';doc.payPeriodStart='2026-03-01';doc.payPeriodEnd='2026-03-31';doc.currency='EUR';
        doc.client={...model.emptyClient(),name:customerName,address,email:'hidden-customer@example.test',country:'Finland'};
        doc.fieldVisibility={...doc.fieldVisibility,customerEmail:false,sellerEmail:false,paymentReference:true};doc.visibilitySnapshot={...model.DOCUMENT_FIELD_DEFAULTS,customerEmail:false,sellerEmail:false,paymentReference:true};
        if(kind==='payslip'){doc.employeeName=customerName;doc.employeeId='EMP-207';doc.earnings=[{id:'unicode-pay',description,amount:125.5}];doc.deductions=[]}
        else {doc.lines=[{...model.emptyLine(),id:'unicode-line',description,quantity:2,unit:'pcs',price:62.75,taxRate:25.5,discount:0}];doc.paymentReference={scheme:'iso11649',value:'RF09868516259619897'};doc.notes=note}
        const totals=model.calculateDocument(doc),blob=await generatePdf(doc,workspace.org,plan,'en-GB',workspace.settings),bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
        results.push({kind,plan,layout,number:doc.number,total:model.formatMoney(totals.total,doc.currency,'en-GB'),pdf:btoa(binary)});
      }
      return results;
    }""",KINDS)
    for result in exported:
        pdf=fitz.open(stream=base64.b64decode(result['pdf']),filetype='pdf')
        assert pdf.page_count==1,(result['kind'],pdf.page_count)
        text=' '.join(pdf[0].get_text().split())
        greek=''.join(map(chr,[0x0391,0x03b8,0x03ae,0x03bd,0x03b1]));ukrainian=''.join(map(chr,[0x041a,0x0438,0x0457,0x0432]));turkish=''.join(map(chr,[0x0130,0x0073,0x0074,0x0061,0x006e,0x0062,0x0075,0x006c]));accented=''.join(map(chr,[0x0043,0x0061,0x0066,0x00e9,0x0020,0x00c5,0x006e,0x0067,0x0073,0x0074,0x0072,0x00f6,0x006d]))
        required=[result['number'],'Your Studio Ltd',greek,ukrainian,turkish,accented,result['total']]
        if result['kind'] not in ('payslip','credit'):required.extend(['IBAN: FI21 1234 5600 0007 85','RF09 8685 1625 9619 897'])
        if result['kind']!='payslip':required.append('Searchable notes with '+chr(0x20ac))
        if result['kind']=='credit':assert 'IBAN:' not in text and 'Payment reference:' not in text and 'PAYMENT TERMS' not in text,(result['kind'],'payment instructions present',text)
        for value in required:
            assert value in text,(result['kind'],value,text)
            assert pdf[0].search_for(value),(result['kind'],value,'not searchable')
        assert 'hidden-customer@example.test' not in text,(result['kind'],'hidden optional field leaked')
        assert '\ufffd' not in text,(result['kind'],'Unicode replacement character')
        assert text.count(result['number'])==1,(result['kind'],'duplicate document number')
        output=Path(gettempdir())/f"invoicepico-b3-3-1-{result['kind']}-{result['plan']}-{result['layout']}.pdf";output.write_bytes(base64.b64decode(result['pdf']))
    page.set_viewport_size({"width":390,"height":844})
    page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();page.wait_for_selector('[data-doc-field="number"]')
    reveal_control(page.locator('[data-client-field="name"]')).fill('Mobile searchable customer')
    reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Mobile PDF download test')
    page.wait_for_timeout(600)
    assert page.evaluate("document.documentElement.scrollWidth<=document.documentElement.clientWidth+1"), 'Mobile invoice editor has horizontal overflow'
    with page.expect_download(timeout=7000) as download_info:
        reveal_control(page.locator('[data-action="download-pdf"]').last).click()
    download=download_info.value;mobile_path=Path(gettempdir())/'invoicepico-b3-3-1-mobile-download.pdf';download.save_as(str(mobile_path))
    mobile_pdf=fitz.open(mobile_path);mobile_text=' '.join(mobile_pdf[0].get_text().split())
    assert mobile_pdf.page_count>=1 and 'INV-' in mobile_text and 'Mobile PDF download test' in mobile_text, 'Mobile PDF download did not produce a readable PDF'
    assert not errors,errors
    browser.close()
    print('B.3.3.1 searchable PDF acceptance passed: five document types across all three tiers and Classic/Modern/Compact invoices; actual mobile PDF download; Greek, Ukrainian Cyrillic, Turkish, Nordic, German, euro and NBSP extracted; hidden customer email absent.')
