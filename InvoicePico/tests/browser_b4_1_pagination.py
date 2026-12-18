"""Focused ordinary-invoice PDF pagination and payment-code regression."""
import base64
import os
from pathlib import Path
import fitz
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
COUNTS=(1,10,28,30,100)

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000})
    page.goto(BASE,wait_until='domcontentloaded')
    page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click()
    results=page.evaluate("""async counts=>{
      const model=await import('./src/model.js'),{generatePdf}=await import('./src/pdf.js');
      const workspace=model.demoWorkspaces('en')[2];workspace.plan='entrepreneur';
      workspace.settings.paymentProfileCountry='FI';workspace.settings.documentFieldVisibility={...workspace.settings.documentFieldVisibility,bankBarcode:true,virtualBankBarcode:true};
      const result=[];
      for(const count of counts){
        const doc=model.makeDocument(workspace,'invoice');doc.brandingSnapshot={...doc.brandingSnapshot,plan:'entrepreneur',layout:'classic'};doc.documentLanguage='en';doc.paymentProfileCountry='FI';doc.paymentReference={scheme:'fiDomestic',value:'868516259619897',unsupportedScheme:''};doc.fieldVisibility={...doc.fieldVisibility,bankBarcode:true,virtualBankBarcode:true};
        doc.number='PAGINATION-'+count;doc.lines=Array.from({length:count},(_,i)=>({...model.emptyLine(),id:'row-'+String(i+1).padStart(3,'0'),description:'ROW-'+String(i+1).padStart(3,'0')+' consulting service',quantity:1,price:10,taxRate:0,discount:0}));
        const blob=await generatePdf(doc,workspace.org,'entrepreneur','en-GB',workspace.settings),bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
        result.push({count,number:doc.number,pdf:btoa(binary)});
      }
      return result;
    }""",list(COUNTS))
    browser.close()

for result in results:
    pdf=fitz.open(stream=base64.b64decode(result['pdf']),filetype='pdf')
    pages=[page.get_text() for page in pdf]
    all_text='\n'.join(pages)
    rows=[f'ROW-{i:03d}' for i in range(1,result['count']+1)]
    for row in rows:
        assert all_text.count(row)==1,(result['count'],row,all_text.count(row))
    assert result['number'] in all_text,(result['count'],'document number missing')
    assert 'TOTAL DUE' in all_text or 'TOTAL' in all_text,(result['count'],'document total missing')
    assert all(f'Page {index+1} of {pdf.page_count}' in text for index,text in enumerate(pages)),(result['count'],'footer page numbers missing')
    assert 'Finnish bank barcode' in pages[0] and 'Virtual bank barcode' in pages[0],(result['count'],'payment code labels not on page one')
    assert all(sum(1 for row in rows if row in text)>0 for text in pages),(result['count'],'blank invoice continuation page')
    counts_by_page=[sum(text.count(row) for row in rows) for text in pages]
    print(f"{result['count']} lines: {pdf.page_count} pages; line distribution {counts_by_page}; searchable rows once; total/footer present; payment codes page 1")
