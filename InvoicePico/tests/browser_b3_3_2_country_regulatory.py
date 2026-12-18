"""B.3.3.2 acceptance for first-page payment layout, country presets, and manual evidence."""
import base64
import os
from pathlib import Path
from tempfile import gettempdir
import fitz
from ux_controls import reveal_control, wait_for_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get("INVOICEPICO_TEST_URL","http://127.0.0.1:8766/InvoicePico/")
EDGE=Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")

def launch_options():
    options={"headless":True,"args":["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"): options["executable_path"]=os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists(): options["executable_path"]=str(EDGE)
    return options

with sync_playwright() as playwright:
    browser=playwright.chromium.launch(**launch_options())
    context=browser.new_context(viewport={"width":1440,"height":1000},reduced_motion="reduce")
    page=context.new_page();errors=[];page.on("pageerror",lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until="domcontentloaded");page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_selector("main#page-content")
    result=page.evaluate("""async()=>{
      const model=await import('./src/model.js'),pdf=await import('./src/pdf.js'),{readWorkspace}=await import('./src/db.js');
      const workspace=await readWorkspace(localStorage.getItem('invoicepico_active')),source=model.makeDocument(workspace,'invoice');
      source.number='B332-COUNTRY-001';source.currency='EUR';source.sellerSnapshot=structuredClone(workspace.org);source.client={...model.emptyClient(),name:'Country Layout Test'};
      source.paymentProfileCountry='FI';source.paymentReference={scheme:'fiDomestic',value:'123453',unsupportedScheme:''};source.sepaRemittanceMode='unstructured';source.sepaPaymentMessage='123453';
      source.lines=[{...model.emptyLine(),id:'short',description:'Searchable payment layout',quantity:1,price:250,taxRate:25.5,discount:0}];
      source.fieldVisibility={bankBarcode:true,virtualBankBarcode:true,epcQr:true,regulatoryIdentifier:true,regulatoryTimestamp:true,regulatoryAuthorityCode:true,regulatoryVerificationUrl:true,regulatoryNotes:true};
      source.regulatoryEvidence=model.sanitizeRegulatoryEvidence({jurisdiction:'MX',fiscalDocumentType:'CFDI',authoritySystemId:'SAT',authorizationId:'MANUAL-UNVERIFIED-001',series:'A',issuedAt:'2026-12-11T09:30',payloadReference:'local:payload',verificationUrl:'https://example.test/verify',authorityPayload:'original-authority-payload',source:'manual',verificationStatus:'verified',validationEvidence:'checksum passed',validatedAt:'2026-12-11T09:30:00Z',notes:'Added for review'});
      const layouts=['fi','ee','de','nl','se'],short=[];
      for(const countryLayout of layouts){const document=structuredClone(source);document.brandingSnapshot={...document.brandingSnapshot,countryLayout};const pages=pdf.renderDocumentPages(document,document.sellerSnapshot,'entrepreneur',null,'en-GB',workspace.settings,{pdfTextOnly:true});short.push({countryLayout,count:pages.length,qrPages:pages.map((item,index)=>item.__vectorQrRects?.length?index:-1).filter(index=>index>=0),barcodePages:pages.map((item,index)=>item.__vectorRects?.length?index:-1).filter(index=>index>=0)})}
      const long=[];for(const countryLayout of layouts){const document=structuredClone(source);document.brandingSnapshot={...document.brandingSnapshot,countryLayout};document.lines=Array.from({length:28},(_,index)=>({...source.lines[0],id:`long-${index}`,description:`Extended service ${index+1} with detailed scope and supporting work`}));const pages=pdf.renderDocumentPages(document,document.sellerSnapshot,'entrepreneur',null,'en-GB',workspace.settings,{pdfTextOnly:true});long.push({countryLayout,count:pages.length,qrPages:pages.map((item,index)=>item.__vectorQrRects?.length?index:-1).filter(index=>index>=0),barcodePages:pages.map((item,index)=>item.__vectorRects?.length?index:-1).filter(index=>index>=0)})}
      const issued=structuredClone(source);issued.status='sent';issued.regulatoryEvidenceSnapshot=structuredClone(issued.regulatoryEvidence);issued.visibilitySnapshot={...model.DOCUMENT_FIELD_DEFAULTS,...issued.fieldVisibility};
      const blob=await pdf.generatePdf(issued,issued.sellerSnapshot,'entrepreneur','en-GB',workspace.settings),bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
      return {short,long,issuedPdf:btoa(binary),modelStatus:issued.regulatoryEvidenceSnapshot.verificationStatus};
    }""")
    assert len(result['short'])==5 and all(item['count']==2 and item['qrPages']==[0] and item['barcodePages']==[0] for item in result['short']),result['short']
    assert len(result['long'])==5 and all(item['count']>1 and item['qrPages']==[0] and item['barcodePages']==[0] for item in result['long']),result['long']
    assert result['modelStatus']=='unverified', 'Manual regulatory evidence must remain unverified.'
    output=Path(gettempdir())/'invoicepico-b3-3-2-regulatory.pdf';output.write_bytes(base64.b64decode(result['issuedPdf']))
    document=fitz.open(output);text=' '.join(' '.join(p.get_text().split()) for p in document)
    for required in ['MANUAL-UNVERIFIED-001','original-authority-payload','https://example.test/verify','Status: unverified']:
        assert required in text,(required,text)
        assert any(p.search_for(required) for p in document),f'{required} must remain selectable/searchable'
    assert 'Status: verified' not in text, 'Manual evidence must never render as verified.'
    for width in [320,375,390,430,768,1024,1440,1920]:
        page.set_viewport_size({"width":width,"height":900});page.evaluate("location.hash='#/app/settings'");page.wait_for_timeout(80)
        assert page.evaluate("document.documentElement.scrollWidth<=document.documentElement.clientWidth+1"),f'horizontal overflow at {width}px'
    page.set_viewport_size({"width":390,"height":844});page.evaluate("location.hash='#/app/documents'")
    reveal_control(page.locator('[data-action="new-doc"][data-kind="invoice"]').first).click();wait_for_control(page,'.regulatory-evidence-card')
    assert page.locator('.regulatory-evidence-card').get_by_text('Status: unverified').is_visible()
    assert 'not a cleared fiscal invoice' in page.locator('.regulatory-evidence-card').inner_text().lower()
    assert not errors,errors
    browser.close()
    print('B.3.3.2 browser acceptance passed: five country layouts, first-page QR/barcode placement, long-invoice pagination, searchable unverified regulatory appendix, and eight responsive widths.')
