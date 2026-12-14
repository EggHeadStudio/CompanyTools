"""Independent PDF pagination, geometry, content and payment-code acceptance for B.4.4.2."""
import base64, json, os, time
from pathlib import Path
from tempfile import gettempdir
import cv2
import fitz
import numpy as np
from PIL import Image, ImageOps, ImageDraw
from playwright.sync_api import sync_playwright

PROJECT=Path(__file__).resolve().parents[1]
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
WIDTHS=(320,375,390,430,768,1024,1440,1920)
CASES=[{'count':n,'codes':False,'layout':'classic','country':'standard'} for n in (1,10,28,30,100)]
CASES += [{'count':n,'codes':True,'layout':'classic','country':'standard'} for n in (10,30,100)]

with sync_playwright() as playwright:
    browser=playwright.chromium.launch(headless=True,args=['--no-sandbox'])
    page=browser.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce')
    errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto(BASE,wait_until='domcontentloaded')
    results=page.evaluate('''async cases=>{
      const model=await import('./src/model.js'),pdf=await import('./src/pdf.js'),workspace=model.demoWorkspaces('en')[2];
      workspace.plan='entrepreneur';workspace.org={...workspace.org,name:'Northline Services Oy',email:'billing@northline.example',address:'Harbor Road 17',postalCode:'00100',city:'Helsinki',country:'Finland',vatId:'FI12345678',registration:'1234567-8',phone:'+358 40 123 4567',website:'northline.example',iban:'FI21 1234 5600 0007 85',bic:'NDEAFIHH'};
      const warmup=model.makeDocument(workspace,'invoice');warmup.lines=[{...model.emptyLine(),id:'warmup',description:'PDF font and export warmup',quantity:1,price:1,taxRate:0}];await pdf.pdfFromCanvases(pdf.renderDocumentPages(warmup,workspace.org,'entrepreneur',null,'en-GB',workspace.settings,{pdfTextOnly:true}));
      const output=[];
      for(const fixture of cases){
        const doc=model.makeDocument(workspace,'invoice');doc.number=`LAYOUT-${fixture.count}-${fixture.codes?'CODES':'PLAIN'}`;doc.status='draft';doc.issueDate='2026-12-10';doc.dueDate='2026-12-24';doc.documentLanguage='en';doc.paymentProfileCountry='FI';doc.paymentReference={scheme:'iso11649',value:'RF09868516259619897',unsupportedScheme:''};doc.sepaRemittanceMode='rf';doc.brandingSnapshot={...doc.brandingSnapshot,plan:'entrepreneur',layout:fixture.layout,countryLayout:fixture.country};
        doc.client={...doc.client,id:'layout-customer',name:'Lumen Works Oy',address:'Market Street 4',postalCode:'00120',city:'Helsinki',country:'Finland',email:'accounts@lumen.example',vatId:'FI87654321',registrationNumber:'7654321-0'};
        doc.fieldVisibility={...doc.fieldVisibility,paymentTerms:true,paymentDetails:true,notes:true,bankBarcode:fixture.codes,virtualBankBarcode:fixture.codes,epcQr:fixture.codes};
        doc.lines=Array.from({length:fixture.count},(_,i)=>({...model.emptyLine(),id:`line-${String(i+1).padStart(3,'0')}`,description:`LINE-${String(i+1).padStart(3,'0')} professional service`,quantity:1,unit:'hours',price:i+1,taxRate:25.5,discount:0}));
        const started=performance.now(),pages=pdf.renderDocumentPages(doc,workspace.org,'entrepreneur',null,'en-GB',workspace.settings,{pdfTextOnly:true}),blob=await pdf.pdfFromCanvases(pages),exportMs=performance.now()-started,bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
        const totals=model.calculateDocument(doc);output.push({count:fixture.count,codes:fixture.codes,layout:fixture.layout,country:fixture.country,number:doc.number,total:model.formatMoney(totals.total,doc.currency,'en-GB'),lineAmounts:totals.lines.map(line=>model.formatMoney(line.total,doc.currency,'en-GB')),size:blob.size,exportMs,pages:pages.length,pdf:btoa(binary)});
      }
      return output;
    }''',CASES)
    assert not errors,errors

    # Representative style and country combinations use the same production renderer.
    style_cases=page.evaluate('''async()=>{
      const model=await import('./src/model.js'),{renderDocumentPages}=await import('./src/pdf.js'),workspace=model.demoWorkspaces('en')[2],source=model.makeDocument(workspace,'invoice');
      source.number='STYLE-ACCEPTANCE';source.documentLanguage='en';source.client={...source.client,name:'Lumen Works'};source.lines=Array.from({length:30},(_,i)=>({...model.emptyLine(),id:`style-${i}`,description:`STYLE-LINE-${String(i+1).padStart(2,'0')} consulting service`,quantity:1,price:25,taxRate:25.5,discount:0}));
      const combinations=[['simple','classic','standard'],['advanced','classic','fi'],['entrepreneur','modern','de'],['entrepreneur','modern','nl'],['entrepreneur','compact','se'],['entrepreneur','classic','ee']];return combinations.map(([plan,layout,country])=>{const doc=structuredClone(source);doc.brandingSnapshot={...doc.brandingSnapshot,plan,layout,countryLayout:country};const pages=renderDocumentPages(doc,workspace.org,plan,null,'en-GB',workspace.settings,{pdfTextOnly:true});return {plan,layout,country,pages:pages.length,rows:pages.reduce((n,p)=>n+(p.__pdfTextCommands||[]).filter(c=>/^STYLE-LINE-/.test(c.text)).length,0)}})
    }''')
    assert len(style_cases)==6 and all(item['rows']==30 and item['pages']<=3 for item in style_cases),style_cases
    long_case=page.evaluate('''async()=>{
      const model=await import('./src/model.js'),pdf=await import('./src/pdf.js'),workspace=model.demoWorkspaces('en')[2],doc=model.makeDocument(workspace,'invoice');
      doc.number='LONG-CONTENT-ACCEPTANCE';doc.documentLanguage='en';doc.client={...doc.client,name:'Lumen Customer Long Content Ltd',address:Array(7).fill('Customer Boulevard with an intentionally long delivery and records address').join(' '),postalCode:'00120',city:'Helsinki',country:'Finland',email:'long-content-contact@lumen.example'};
      doc.notes='NOTES-START '+Array(70).fill('This long supplementary note is measured and wrapped across continuation content without cutting words or covering totals.').join(' ')+' NOTES-END';
      doc.lines=[1,2,3].map(index=>({...model.emptyLine(),id:`long-${index}`,description:`LONG-LINE-${index}-START ${Array(12).fill('professional consulting and implementation service detail').join(' ')} LONG-LINE-${index}-END`,quantity:index,price:125.5,taxRate:25.5,discount:0}));
      const pages=pdf.renderDocumentPages(doc,workspace.org,'entrepreneur',null,'en-GB',workspace.settings,{pdfTextOnly:true}),blob=await pdf.pdfFromCanvases(pages),bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));return {pages:pages.length,pdf:btoa(binary),number:doc.number};
    }''')
    browser.close()

output_dir=Path(gettempdir())/'invoicepico-b4-4-2';output_dir.mkdir(parents=True,exist_ok=True)
print('Rendered pagination cases:',[(row['count'],row['codes'],row['pages']) for row in results],flush=True)
metrics=[];evidence=[]
limits={(False,1):1,(False,10):1,(False,28):2,(False,30):2,(False,100):6,(True,10):2,(True,30):3,(True,100):8}
for result in results:
    raw=base64.b64decode(result['pdf']);pdf=fitz.open(stream=raw,filetype='pdf');pages=list(pdf);texts=[item.get_text() for item in pages];all_text='\n'.join(texts)
    assert len(pages)<=limits[(result['codes'],result['count'])],(result['count'],result['codes'],len(pages),limits[(result['codes'],result['count'])])
    assert len(pages)>=1 and all(abs(item.rect.width-595.28)<1 and abs(item.rect.height-841.89)<1 for item in pages),(result['number'],'not A4')
    markers=[f'LINE-{i:03d}' for i in range(1,result['count']+1)]
    for marker in markers:assert all_text.count(marker)==1,(result['number'],marker,all_text.count(marker))
    positions=[]
    for page_index,item in enumerate(pages):
        text=item.get_text()
        assert f'Page {page_index+1} of {len(pages)}' in text,(result['number'],page_index,'page indicator absent')
        assert any(marker in text for marker in markers),(result['number'],page_index,'empty continuation page')
        words=item.get_text('words')
        assert all(w[0]>=-0.5 and w[1]>=-0.5 and w[2]<=item.rect.width+0.5 and w[3]<=item.rect.height+0.5 for w in words),(result['number'],page_index,'text outside page bounds')
        for marker in markers:
            found=item.search_for(marker)
            if found:positions.append((page_index,found[0].y0,found[0].x0,marker))
    assert [entry[3] for entry in sorted(positions)]==markers,(result['number'],'line order changed')
    assert 'Northline Services Oy' in all_text and 'Lumen Works Oy' in all_text and result['number'] in all_text,(result['number'],'party or identifier missing')
    assert 'TOTAL DUE' in all_text and result['total'].replace('\u00a0',' ') in all_text.replace('\u00a0',' '),(result['number'],'total is missing or incorrect')
    normalized_text=all_text.replace('\u00a0',' ')
    for amount in result['lineAmounts']:
        assert amount.replace('\u00a0',' ') in normalized_text,(result['number'],'line amount missing or incorrect',amount)
    if result['codes']:
        assert all('Finnish bank barcode' in texts[0] and 'Virtual payment code' in texts[0] and 'EPC SEPA payment QR' in texts[0] for _ in [0]),(result['number'],'payment codes not on page one')
        assert all(not any(key in text for key in ('Finnish bank barcode','Virtual payment code','EPC SEPA payment QR')) for text in texts[1:]),(result['number'],'payment codes repeated after page one')
    pdf_path=output_dir/f"{result['count']}-{'codes' if result['codes'] else 'plain'}.pdf";pdf_path.write_bytes(raw)
    if result['count'] in (10,30,100) and (result['count']==10 or result['codes']):
        evidence.append((result['number'],pages[0].get_pixmap(matrix=fitz.Matrix(1.3,1.3),alpha=False).pil_image()))
    metrics.append({key:result[key] for key in ('count','codes','layout','country','size','exportMs')}|{'pages':len(pages),'rowsPerPage':[sum(text.count(marker) for marker in markers) for text in texts]})

long_pdf=fitz.open(stream=base64.b64decode(long_case['pdf']),filetype='pdf');long_text='\n'.join(item.get_text() for item in long_pdf)
long_pdf_path=output_dir/'long-content.pdf';long_pdf_path.write_bytes(base64.b64decode(long_case['pdf']))
assert len(long_pdf)>=2 and len(long_pdf)<=6,(len(long_pdf),'long-content pagination outside expected range')
assert long_text.count('LONG-CONTENT-ACCEPTANCE')==len(long_pdf),'continuation header must repeat the document number on each page'
for marker in ['Lumen Customer Long Content Ltd','LONG-LINE-1-START','LONG-LINE-1-END','LONG-LINE-2-START','LONG-LINE-2-END','LONG-LINE-3-START','LONG-LINE-3-END','NOTES-START','NOTES-END']:
    assert long_text.count(marker)==1,('long content clipped, lost or duplicated',marker,long_text.count(marker))
for item in long_pdf:
    assert all(word[0]>=-0.5 and word[1]>=-0.5 and word[2]<=item.rect.width+0.5 and word[3]<=item.rect.height+0.5 for word in item.get_text('words')),('long content outside page',item.number)

# Independent QR decoding and printable Code 128 vector measurement from the exported PDF.
qr_pdf=fitz.open(output_dir/'10-codes.pdf');first=qr_pdf[0];pix=first.get_pixmap(matrix=fitz.Matrix(3,3),alpha=False);image=np.frombuffer(pix.samples,dtype=np.uint8).reshape(pix.height,pix.width,pix.n);decoded,points,_=cv2.QRCodeDetector().detectAndDecode(cv2.cvtColor(image,cv2.COLOR_RGB2BGR))
assert points is not None and decoded.startswith('BCD\n002\n1\nSCT\n') and 'FI2112345600000785' in decoded.replace(' ','').replace('\n',''),(decoded,points)
barcode_drawings=[drawing for drawing in first.get_drawings() if 30<drawing['rect'].height<36]
assert barcode_drawings,[(d['rect'],d['type']) for d in first.get_drawings() if d['type']=='f'][-20:]
union=fitz.Rect(barcode_drawings[0]['rect'])
for drawing in barcode_drawings[1:]:union|=drawing['rect']
symbol_width_mm=union.width/72*25.4;symbol_height_mm=union.height/72*25.4
assert 90<=symbol_width_mm<=96 and 10.5<=symbol_height_mm<=12.5,(symbol_width_mm,symbol_height_mm)

evidence_dir=PROJECT/'docs'/'evidence'/'b4_4_2_pdf';evidence_dir.mkdir(parents=True,exist_ok=True)
long_pages=[]
for index,item in enumerate(long_pdf):
    rendered=item.get_pixmap(matrix=fitz.Matrix(.75,.75),alpha=False).pil_image();tile=Image.new('RGB',(rendered.width+20,rendered.height+42),'#e9e7f2');tile.paste(rendered,(10,30));ImageDraw.Draw(tile).text((10,8),f'Long content page {index+1}',fill='#211d35');long_pages.append(tile)
if long_pages:
    columns=2;tile_w=max(item.width for item in long_pages);tile_h=max(item.height for item in long_pages);rows=(len(long_pages)+columns-1)//columns;sheet=Image.new('RGB',(columns*tile_w,rows*tile_h),'#d7d4e4')
    for index,item in enumerate(long_pages):sheet.paste(item,((index%columns)*tile_w,(index//columns)*tile_h))
    sheet.save(evidence_dir/'long-content-contact-sheet.jpg',quality=90)
thumbs=[]
for title,image in evidence:
    thumb=image.copy();thumb.thumbnail((500,710));canvas=Image.new('RGB',(520,750),'#e9e7f2');canvas.paste(thumb,((520-thumb.width)//2,28));ImageDraw.Draw(canvas).text((12,8),title,fill='#211d35');thumbs.append(canvas)
if thumbs:
    columns=4;rows=(len(thumbs)+columns-1)//columns;sheet=Image.new('RGB',(columns*520,rows*750),'#d7d4e4')
    for index,image in enumerate(thumbs):sheet.paste(image,((index%columns)*520,(index//columns)*750))
    sheet.save(evidence_dir/'pagination-contact-sheet.jpg',quality=90)
(evidence_dir/'pagination-metrics.json').write_text(json.dumps({'fixtures':metrics,'styleCountryCombinations':style_cases,'longContentPages':len(long_pdf),'qrPayloadDecoded':decoded,'finnishBarcodeSymbolMm':{'width':symbol_width_mm,'height':symbol_height_mm}},indent=2),encoding='utf-8')
print('B.4.4.2 pagination acceptance PASS:',json.dumps(metrics,ensure_ascii=False))
print(f'Long-content PDF PASS ({len(long_pdf)} pages, all long markers found once); independent EPC QR decode PASS; Finnish Code 128 bars {symbol_width_mm:.1f} x {symbol_height_mm:.1f} mm; style/country checks {style_cases}; contact sheets {evidence_dir}')
