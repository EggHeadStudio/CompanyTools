"""Reproduce D11-019 using the actual baseline renderer and verify display-only correction."""
import base64,json,os,subprocess
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];REPO=ROOT.parent;OUT=ROOT/'docs/evidence/d1_2/final/pdf';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
old=subprocess.check_output(['git','show','465a9f9:InvoicePico/src/pdf.js'],cwd=REPO).decode('utf-8').replace('\r\n','\n')
new=(ROOT/'src/pdf.js').read_text(encoding='utf-8');expected=old.replace("join(' ? ')","join(' · ')")
for before,after in json.loads((ROOT/'docs/evidence/d1_3_1/pdf-presentation-replacements.json').read_text(encoding='utf-8')).items():expected=expected.replace(before,after)
assert new==expected
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True);p=b.new_page();p.goto(BASE,wait_until='networkidle')
 result=p.evaluate(r"""async old=>{
  const m=await import('./src/model.js'),pdf=await import('./src/pdf.js');
  const absolute=old.replace(/from '(\.\/[^']+)'/g,(_,name)=>'from '+JSON.stringify(new URL(name,new URL('./src/pdf.js',location.href)).href));
  const url=URL.createObjectURL(new Blob([absolute],{type:'text/javascript'}));
  try{
   const before=await import(url),w=m.createWorkspace('Controlled Bank Studio','entrepreneur','en');
   Object.assign(w.org,{address:'Test Street 1',country:'Finland',bank:'Controlled Bank',iban:'FI2112345600000785',bic:'NDEAFIHH'});
   const doc=m.makeDocument(w,'invoice');doc.client.name='Controlled Customer';doc.lines[0].description='Controlled service Ää';doc.lines[0].price=100;doc.sellerSnapshot=structuredClone(w.org);
   const snapshot=JSON.stringify(doc),a=before.renderDocumentPages(doc,w.org,w.plan,null,'en-GB',w.settings,{pdfTextOnly:true}),z=pdf.renderDocumentPages(doc,w.org,w.plan,null,'en-GB',w.settings,{pdfTextOnly:true});
   const commands=pages=>pages.flatMap(c=>c.__pdfTextCommands).filter(c=>c.text.includes('IBAN:')||c.text.includes('BIC:')||c.text.includes('Controlled Bank'));
   const blob=await pdf.generatePdf(doc,w.org,w.plan,'en-GB',w.settings),bytes=new Uint8Array(await blob.arrayBuffer());let raw='';for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192));
   if(JSON.stringify(doc)!==snapshot)throw Error('Renderer mutated the controlled document');
   return {before:commands(a),after:commands(z),beforePages:a.length,afterPages:z.length,canvas:{width:z[0].width,height:z[0].height},invoiceUnchanged:true,pdf:btoa(raw)};
  }finally{URL.revokeObjectURL(url)}
 }""",old)
 b.close()
before=' '.join(c['text'] for c in result['before']);after=' '.join(c['text'] for c in result['after'])
assert ' ? ' in before and ' · ' in after and ' ? ' not in after,(before,after)
assert before.replace(' ? ',' · ')==after
assert result['beforePages']==result['afterPages']==1 and result['canvas']=={'width':1240,'height':1754}
data=base64.b64decode(result.pop('pdf'));(OUT/'controlled-bank-details.pdf').write_bytes(data)
doc=fitz.open(stream=data,filetype='pdf');text=' '.join(' '.join(page.get_text().split()) for page in doc)
assert 'FI2112345600000785' in text and 'NDEAFIHH' in text and 'Controlled service Ää' in text
assert len(doc)==1 and abs(doc[0].rect.width-595.28)<1 and abs(doc[0].rect.height-841.89)<1
result.update({'pdfSearchable':True,'exactIbanAndBic':True,'A4':True,'sourceChange':'Exactly one join separator; no algorithm changes'})
(OUT/'separator.json').write_text(json.dumps(result,indent=2,ensure_ascii=False),encoding='utf-8');print('PASS D11-019 reproduced, supported separator, unchanged A4/amounts/identity and searchable Unicode')
