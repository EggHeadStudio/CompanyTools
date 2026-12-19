"""Independent ET/SV labels in searchable PDFs, all document kinds and three layouts."""
import base64,json
import fitz
from playwright.sync_api import sync_playwright
from d1_3_2_browser_support import OUT,lang,install,READ,go
from ux_controls import reveal_control
PDFS=OUT/'pdf';PDFS.mkdir(exist_ok=True)
expected={'et':{'invoice':'ARVE','quote':'PAKKUMINE','credit':'KREEDITARVE','receipt':'KVIITUNG','payslip':'PALGALEHT','reminder':'MAKSEMEELDETULETUS'},'sv':{'invoice':'FAKTURA','quote':'OFFERT','credit':'KREDITFAKTURA','receipt':'KVITTO','payslip':'LÖNEBESKED','reminder':'BETALNINGSPÅMINNELSE'}}
results=[];independent=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();install(page);lang(page,'fi');frozen=page.evaluate(READ)
 rows=page.evaluate("""async()=>{
  const m=await import('./src/model.js'),pdf=await import('./src/pdf.js'),f=await import('./tests/c2_fixture.mjs'),backup=await import('./src/backup.js');
  const w=f.c2Fixture();w.org.logoData='';w.org.name='Åä Öö Café Oy';w.documents=[];w.paymentLedger=[];w.creditAllocations=[];w.paymentReminders=[];w.recurringTemplates=[];
  const rows=[];const encode=async blob=>{const bytes=new Uint8Array(await blob.arrayBuffer());let raw='';for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(raw)};
  for(const locale of ['et','sv'])for(const layout of ['classic','modern','compact'])for(const kind of ['invoice','quote','credit','receipt','payslip']){
   w.settings.defaultDocumentLanguage=locale;let doc=m.makeDocument(w,kind);doc.id=`d132-${locale}-${layout}-${kind}`;doc.number=doc.id;doc.documentLanguage=locale;doc.currency='EUR';doc.issueDate='2026-12-01';doc.dueDate='2026-12-15';doc.payPeriodStart='2026-12-01';doc.payPeriodEnd='2026-12-31';doc.employeeName='Müller Åä';doc.client={...m.emptyClient(),name:'Müller Åä'};
   doc.lines=[{...m.emptyLine(),id:'line',description:'Åä Öö Café Αθήνα Київ',quantity:1,price:100,taxRate:25.5,discount:0}];doc.earnings=[{id:'pay',description:'Åä Öö Café Αθήνα Київ',amount:125.5}];doc.deductions=[];doc.brandingSnapshot={...doc.brandingSnapshot,plan:'entrepreneur',layout};doc.sourceInvoiceNumber='INV-ORIGINAL-Åä';
   if(kind==='credit'){const source={...structuredClone(doc),kind:'invoice',status:'sent',id:'source-'+doc.id,number:'INV-ORIGINAL-Åä'};w.documents.push(source);doc=m.createCreditNoteFromInvoice(w,source,[{sourceLineId:'line',quantity:1}],'Öö correction','create-'+doc.id);doc.id=`d132-${locale}-${layout}-${kind}`;doc.number=doc.id;}
   if(kind==='invoice'){doc.paymentProfileCountry='FI';doc.paymentReference={scheme:'fiDomestic',value:'559582243294671',unsupportedScheme:''};doc.fieldVisibility.paymentReference=true;doc.sepaRemittanceMode='unstructured';doc.sepaPaymentMessage='559582243294671';}
   const before=JSON.stringify(doc),totals=m.calculateDocument(doc),blob=await pdf.generatePdf(doc,w.org,w.plan,'fi-FI',w.settings);if(JSON.stringify(doc)!==before)throw Error('PDF generation changed document');
   w.documents.push(doc);rows.push({locale,layout,kind,total:totals.total,number:doc.number,pdf:await encode(blob)});
  }
  const fixture=f.c2Fixture();for(const locale of ['et','sv']){const reminder=structuredClone(fixture.paymentReminders[0]);reminder.documentLanguage=locale;reminder.message='Åä Öö Café Αθήνα Київ';rows.push({locale,kind:'reminder',layout:'fixed',number:reminder.id,total:reminder.outstandingMinorUnits/100,pdf:await encode(await pdf.generatePaymentReminderPdf(reminder))})}
  const before=JSON.stringify(w.documents),text=await backup.encryptBackup(w,'D132 synthetic backup passphrase only'),verified=await backup.verifyBackup(text,'D132 synthetic backup passphrase only');
  if(JSON.stringify(verified.workspace.documents)!==before)throw Error('Backup changed document languages or contents');
  return {rows,backupVersion:verified.version,documentLanguagesPreserved:verified.workspace.documents.map(d=>({id:d.id,language:d.documentLanguage}))};
 }""")
 for row in rows['rows']:
  data=base64.b64decode(row.pop('pdf'));name=f'{row["locale"]}-{row["kind"]}-{row["layout"]}';(PDFS/(name+'.pdf')).write_bytes(data);doc=fitz.open(stream=data,filetype='pdf');text=' '.join(' '.join(p.get_text().split()) for p in doc)
  assert expected[row['locale']][row['kind']] in text,(name,text)
  assert 'Åä Öö Café Αθήνα Київ' in text,(name,'Unicode',text)
  if row['kind']!='reminder':
   assert row['total']==125.5,(name,row['total']);assert '125,50' in text,(name,text)
   if row['kind']!='payslip':
    for label in (['MÜÜJA','OSTJA','Vahesumma','MAKS'] if row['locale']=='et' else ['FRÅN','FAKTURERAS TILL','Delsumma','MOMS']):assert label in text,(name,label,text)
   if row['kind']=='invoice':
    for label in (['MAKSETINGIMUSED','MAKSEANDMED','MAKSETÄHTAEG','TASUDA','Makseviide'] if row['locale']=='et' else ['BETALNINGSVILLKOR','BETALNINGSUPPGIFTER','FÖRFALLODATUM','ATT BETALA','Betalningsreferens']):assert label in text,(name,label,text)
    assert '559582243294671' in text.replace(' ',''),(name,'reference',text);assert '15.12.2026' in text
   if row['kind']=='credit':assert 'INV-ORIGINAL-Åä' in text and ('Algse arve number' if row['locale']=='et' else 'Ursprungsfakturans nummer') in text,(name,text)
   if row['kind']=='payslip':
    assert ('TÖÖANDJA' if row['locale']=='et' else 'ARBETSGIVARE') in text,(name,text)
    assert ('TÖÖTAJA' if row['locale']=='et' else 'ANSTÄLLD') in text,(name,text)
    assert ('Palgaperiood' if row['locale']=='et' else 'Löneperiod') in text,(name,text)
    assert '1.12.2026 – 31.12.2026' in text and ' ? ' not in text,(name,text)
  else:
   assert ('Tasumata jääk' if row['locale']=='et' else 'Utestående belopp') in text and '650.00' in text,(name,text)
   assert ('Algse arve number' if row['locale']=='et' else 'Ursprungsfakturans nummer') in text,(name,text);assert 'INV-C2-1' in text
   assert ('ARVE KATTEKS ARVESTATUD KREEDIT' if row['locale']=='et' else 'AVRÄKNAT KREDITBELOPP') in text,(name,text)
   assert 'APPLIED CREDITS' not in text
   headings=['MAKSEANDMED','Makseviide'] if row['locale']=='et' else ['BETALNINGSUPPGIFTER','Betalningsreferens']
   for heading in headings:
    # search_for is case-insensitive and also finds "payment details" inside
    # the polite request. Compare the exact drawn heading spans instead.
    matches=[fitz.Rect(span['bbox']) for block in doc[0].get_text('dict')['blocks'] for line in block.get('lines',[]) for span in line['spans'] if span['text']==heading];assert len(matches)==1,(name,heading,matches)
    for r in matches:
     for block in doc[0].get_text('dict')['blocks']:
      for line in block.get('lines',[]):
       for span in line['spans']:
        if span['text']==heading:continue
        intersection=r & fitz.Rect(span['bbox'])
        assert intersection.is_empty or intersection.get_area()<2,(name,'overlapping payment heading',heading,span)
  for p in doc:
   assert abs(p.rect.width-595.28)<1 and abs(p.rect.height-841.89)<1
   for block in p.get_text('dict')['blocks']:
    for line in block.get('lines',[]):
     for span in line['spans']:
      r=fitz.Rect(span['bbox']);assert r.x0>=-1 and r.x1<=p.rect.width+1 and r.y0>=-1 and r.y1<=p.rect.height+1,(name,'clipped text',span)
  assert '\ufffd' not in text
  (PDFS/(name+'.txt')).write_text(text,encoding='utf-8');doc[0].get_pixmap(matrix=fitz.Matrix(1,1)).save(str(PDFS/(name+'.png')));results.append({**row,'pages':len(doc),'searchableUnicode':True,'textWithinA4':True})
 assert page.locator('[data-interface-language]').input_value()=='fi';assert page.evaluate(READ)==frozen
 for locale in ['en','fi','sv','fi']:lang(page,locale);assert page.evaluate(READ)==frozen
 assert rows['backupVersion']==2 and len(rows['documentLanguagesPreserved'])==36
 context.close()
 # Actual editor selections and downloaded PDFs, independent from Interface Language.
 for ui,document_locale,heading in [('fi','et','ARVE'),('sv','fi','LASKU'),('et','sv','FAKTURA'),('en','sv','FAKTURA')]:
  context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',accept_downloads=True);page=context.new_page();install(page);go(page,'/app/doc/draft','.editor-form');lang(page,ui)
  issued=next(d for d in page.evaluate(READ)['documents'] if d['id']=='invoice-issued')
  reveal_control(page.locator('[data-client-field="name"]')).fill('Müller Åä');reveal_control(page.locator('[data-line="0"][data-lfield="description"]')).fill('Åä Öö Café');reveal_control(page.locator('[data-line="0"][data-lfield="price"]')).fill('100')
  reveal_control(page.locator('#document-language')).select_option(document_locale);reveal_control(page.locator('[data-action="save-doc"]')).click();page.wait_for_function("document.querySelector('[data-save-state]')?.dataset.state==='saved'")
  frozen=page.evaluate(READ);lang(page,'en' if ui!='en' else 'fi');lang(page,ui);assert page.locator('#document-language').input_value()==document_locale;assert page.evaluate(READ)==frozen
  with page.expect_download() as downloaded:reveal_control(page.locator('[data-action="download-pdf"]').last).click()
  data=downloaded.value.path().read_bytes();pdfdoc=fitz.open(stream=data,filetype='pdf');text=' '.join(p.get_text() for p in pdfdoc);assert heading in text,(ui,document_locale,text)
  name=f'independent-ui-{ui}-document-{document_locale}';(PDFS/(name+'.pdf')).write_bytes(data);pdfdoc[0].get_pixmap().save(str(PDFS/(name+'.png')))
  restored=page.evaluate("async()=>{const b=await import('./src/backup.js'),db=await import('./src/db.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active'));return (await b.verifyBackup(await b.encryptBackup(w,'D132 language independence only'),'D132 language independence only')).workspace}")
  assert next(d for d in restored['documents'] if d['id']=='draft')['documentLanguage']==document_locale;assert next(d for d in restored['documents'] if d['id']=='invoice-issued')==issued
  independent.append({'ui':ui,'documentLanguage':document_locale,'actualEditorDownload':True,'searchableHeading':heading,'reopenSwitchAndEncryptedBackupPreserved':True});context.close()
 browser.close()
(OUT/'et-sv-document-language.json').write_text(json.dumps({'result':'PASS','pdfCount':len(results),'additionalInterfaceIndependencePdfs':len(independent),'independence':independent,'cases':results,'backupRoundTripLanguages':rows['documentLanguagesPreserved'],'issuedWorkspaceUnchanged':True,'interfaceLanguageIndependent':True},ensure_ascii=False,indent=2),encoding='utf-8');print('PASS independent ET/SV searchable labels:',len(results),'PDFs +',len(independent),'actual editor downloads; A4, Unicode, all layouts, backup and frozen data')
