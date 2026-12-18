"""A.4 document-language, formatting-locale and localized PDF acceptance."""
import base64
import os
import tempfile
from pathlib import Path
import fitz
import numpy as np
import cv2
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
LOCALES = ["en", "fi", "et", "sv", "de", "es", "tr", "el", "uk", "pl", "lt", "lv"]
KINDS = ["invoice", "quote", "receipt", "credit", "payslip"]


def launch_options():
    options = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("INVOICEPICO_BROWSER"):
        options["executable_path"] = os.environ["INVOICEPICO_BROWSER"]
    elif EDGE.exists():
        options["executable_path"] = str(EDGE)
    return options


with sync_playwright() as playwright:
    browser = playwright.chromium.launch(**launch_options())
    context = browser.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce")
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(BASE, wait_until="domcontentloaded")
    page.evaluate("location.hash='#/signin'")
    reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click()
    page.wait_for_selector("main#page-content")
    out = Path(tempfile.gettempdir()) / "invoicepico-a4-pdf"
    out.mkdir(exist_ok=True)

    pdf_acceptance = page.evaluate("""async ({locales,kinds})=>{
      const {readWorkspace}=await import('./src/db.js');
      const model=await import('./src/model.js'), i18n=await import('./src/i18n.js');
      const {generatePdf,renderDocumentPages}=await import('./src/pdf.js');
      function legacyRasterPdf(canvases){
        const enc=new TextEncoder(),parts=[];let pos=0;const offsets=[0],NL=String.fromCharCode(10);
        const push=value=>{const bytes=typeof value==='string'?enc.encode(value):value;parts.push(bytes);pos+=bytes.length};
        const object=(id,value)=>{offsets[id]=pos;push(`${id} 0 obj${NL}`);if(Array.isArray(value))value.forEach(push);else push(value);push(`${NL}endobj${NL}`)};
        push(`%PDF-1.4${NL}%InvoicePico${NL}`);object(1,'<< /Type /Catalog /Pages 2 0 R >>');
        const kids=canvases.map((_,i)=>`${3+i*3} 0 R`).join(' ');object(2,`<< /Type /Pages /Count ${canvases.length} /Kids [${kids}] >>`);
        canvases.forEach((canvas,i)=>{
          const pageId=3+i*3,contentId=4+i*3,imgId=5+i*3,data=canvas.toDataURL('image/jpeg',.91).split(',')[1],binary=atob(data),jpeg=new Uint8Array(binary.length);
          for(let index=0;index<binary.length;index++)jpeg[index]=binary.charCodeAt(index);
          object(pageId,`<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /Im0 ${imgId} 0 R >> >> /Contents ${contentId} 0 R >>`);
          let vectors='';
          for(const [boxName,rectName] of [['__vectorQuietZone','__vectorRects'],['__vectorQrQuietZone','__vectorQrRects']])if(canvas[boxName]&&canvas[rectName]?.length){
            const box=canvas[boxName];vectors+=`q${NL}1 1 1 rg${NL}${(box.x*595.28/1240).toFixed(3)} ${(841.89-(box.y+box.height)*841.89/1754).toFixed(3)} ${(box.width*595.28/1240).toFixed(3)} ${(box.height*841.89/1754).toFixed(3)} re f${NL}0 0 0 rg${NL}${canvas[rectName].map(rect=>`${(rect.x*595.28/1240).toFixed(3)} ${(841.89-(rect.y+rect.height)*841.89/1754).toFixed(3)} ${(rect.width*595.28/1240).toFixed(3)} ${(rect.height*841.89/1754).toFixed(3)} re f${NL}`).join('')}Q${NL}`;
          }
          const stream=['q','595.28 0 0 841.89 0 0 cm','/Im0 Do','Q',vectors].join(NL)+NL;
          object(contentId,[`<< /Length ${enc.encode(stream).length} >>${NL}stream${NL}`,stream,'endstream']);
          object(imgId,[`<< /Type /XObject /Subtype /Image /Width 1240 /Height 1754 /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length ${jpeg.length} >>${NL}stream${NL}`,jpeg,`${NL}endstream`]);
        });
        const xref=pos;push(`xref${NL}0 ${offsets.length}${NL}0000000000 65535 f ${NL}`);for(let id=1;id<offsets.length;id++)push(`${String(offsets[id]).padStart(10,'0')} 00000 n ${NL}`);
        push(`trailer${NL}<< /Size ${offsets.length} /Root 1 0 R >>${NL}startxref${NL}${xref}${NL}%%EOF`);return new Blob(parts,{type:'application/pdf'});
      }
      const workspace=await readWorkspace(localStorage.getItem('invoicepico_active'));
      const sellerName=String.fromCodePoint(0x004d,0x00e1,0x006c,0x0061,0x0067,0x0061,0x0020,0x00c5,0x006e,0x0067,0x0073,0x0074,0x0072,0x00f6,0x006d,0x0020,0x004f,0x0079);
      const unicodeSample=String.fromCodePoint(0x0043,0x0061,0x0066,0x00e9,0x0020,0x00c5,0x006e,0x0067,0x0073,0x0074,0x0072,0x00f6,0x006d,0x0020,0x2022,0x0020,0x0391,0x03b8,0x03ae,0x03bd,0x03b1,0x0020,0x2022,0x0020,0x041a,0x0438,0x0457,0x0432,0x0020,0x2022,0x0020,0x0104,0x0105,0x0020,0x0116,0x0117,0x0020,0x0141,0x0142,0x0020,0x0143,0x0144,0x0020,0x0130,0x0131,0x0020,0x011e,0x011f,0x0020,0x015e,0x015f,0x0020,0x00df,0x0020,0x00d5,0x00f5,0x0020,0x0160,0x0161,0x0020,0x017d,0x017e);
      workspace.org={...workspace.org,name:sellerName,country:'Finland',email:'seller@example.test',iban:'FI21 1234 5600 0007 85',bic:'NDEAFIHH'};
      const originalFill=CanvasRenderingContext2D.prototype.fillText;
      const originalData=HTMLCanvasElement.prototype.toDataURL;
      let texts=[],currentText=null;
      CanvasRenderingContext2D.prototype.fillText=function(value,...args){texts.push(String(value));return originalFill.call(this,value,...args)};
      HTMLCanvasElement.prototype.toDataURL=function(type,...args){if(this.__pdfTextCommands&&currentText)currentText.push(...this.__pdfTextCommands.map(command=>command.text));return originalData.call(this,type,...args)};
      const answer=[];
      for(const locale of locales)for(const kind of kinds){
        const doc=model.makeDocument(workspace,kind);doc.documentLanguage=locale;doc.number=`A4-${kind.toUpperCase()}-001`;doc.issueDate='2026-03-04';doc.dueDate='2026-03-15';doc.payPeriodStart='2026-03-01';doc.payPeriodEnd='2026-03-31';doc.currency='EUR';
        doc.client={...model.emptyClient(),name:String.fromCodePoint(0x0391,0x03b8,0x03ae,0x03bd,0x03b1,0x0020,0x041a,0x0438,0x0457,0x0432),country:'Finland',email:'client@example.test'};
        if(kind==='payslip'){doc.employeeName=doc.client.name;doc.earnings=[{id:'a4-pay',description:unicodeSample,amount:125}];doc.deductions=[]}
        else doc.lines=[{...model.emptyLine(),id:'a4-line',description:unicodeSample,quantity:1,unit:'pcs',price:125,taxRate:0,discount:0}];
        const totals=model.calculateDocument(doc),beforeCurrency=model.formatMoney(totals.total,'EUR','fi-FI'),beforeDate=model.formatDate(doc.issueDate,'fi-FI');
        const expectedLabel=kind==='payslip'?i18n.t('Gross pay',locale):i18n.t('Subtotal',locale),expectedType=i18n.t(model.KIND[kind],locale);
        const oldStarted=performance.now(),oldPages=renderDocumentPages(doc,workspace.org,workspace.plan,null,'fi-FI',workspace.settings),oldBlob=legacyRasterPdf(oldPages),legacyMs=performance.now()-oldStarted;
        texts=[];currentText=texts;const exportStarted=performance.now(),blob=await generatePdf(doc,workspace.org,workspace.plan,'fi-FI'),exportMs=performance.now()-exportStarted;const captured=[...texts],pdfBytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<pdfBytes.length;i+=8192)binary+=String.fromCharCode(...pdfBytes.subarray(i,i+8192));
        const oldBytes=kind==='invoice'?new Uint8Array(await oldBlob.arrayBuffer()):null;let oldBinary='';if(oldBytes)for(let i=0;i<oldBytes.length;i+=8192)oldBinary+=String.fromCharCode(...oldBytes.subarray(i,i+8192));
        const row={locale,kind,total:totals.total,expectedTotal:beforeCurrency,expectedDate:beforeDate,expectedLabel,expectedType,number:doc.number,iban:workspace.org.iban,texts:captured,pdfBytes:blob.size,pdfBase64:btoa(binary),exportMs,legacyPdfBytes:oldBlob.size,legacyExportMs:legacyMs,legacyPdfBase64:oldBinary?btoa(oldBinary):null};
        const errors=[];
        if(totals.total!==125)errors.push('financial total changed');
        if(!captured.includes(expectedLabel.toUpperCase())&&!captured.includes(expectedLabel))errors.push('document label');
        if(!captured.some(text=>text.includes(beforeCurrency)))errors.push('Finnish-formatted total');
        if(!captured.includes(beforeDate))errors.push('Finnish-formatted date');
        if(!captured.includes(doc.number))errors.push('document number');
        if(!captured.includes('EUR'))errors.push('currency code');
        if(!captured.includes(expectedType.toUpperCase())&&!captured.includes(expectedType))errors.push('document type label');
        if(!['payslip','credit'].includes(kind)&&!captured.some(text=>text.includes(workspace.org.iban)))errors.push('payment details');
        if(kind==='credit'&&captured.some(text=>text.includes(workspace.org.iban)))errors.push('credit note contains payment instructions');
        if(!captured.some(text=>text.includes('Caf\u00e9'))||!captured.some(text=>text.includes('\u00c5ngstr\u00f6m'))||!captured.some(text=>text.includes('\u0391\u03b8\u03ae\u03bd\u03b1'))||!captured.some(text=>text.includes('\u041a\u0438\u0457\u0432')))errors.push('Unicode sample content');
        if([...'\u0104\u0105\u0116\u0117\u0141\u0142\u0143\u0144\u0130\u0131\u011e\u011f\u015e\u015f\u00df\u00d5\u00f5\u0160\u0161\u017d\u017e'].some(character=>!captured.some(text=>text.includes(character))))errors.push('Polish, Lithuanian, Latvian or Turkish glyph coverage');
        if(captured.some(text=>text.includes('\uFFFD')))errors.push('replacement character');
        if(blob.size<3000)errors.push('PDF output size');
        if(locale==='de'&&kind==='invoice'&&(!captured.includes('RECHNUNG')||captured.includes('INVOICE')))errors.push('German labels mixed with English');
        row.failures=errors;answer.push(row);
        if(kind==='invoice'){
          const previewPages=(await import('./src/pdf.js')).renderDocumentPages(doc,workspace.org,workspace.plan,null,'fi-FI',workspace.settings);row.previewPng=previewPages[0].toDataURL('image/png');
          for(const layout of ['classic','modern','compact']){
            doc.brandingSnapshot={...doc.brandingSnapshot,plan:'entrepreneur',layout};texts=[];currentText=texts;
            const layoutPdf=await generatePdf(doc,workspace.org,'entrepreneur','fi-FI');
            if(layoutPdf.size<3000)row.failures.push(`empty ${layout} PDF`);
          }
        }
      }
      const longRuns=[],benchOrg={...workspace.org,name:'MÃ¡laga Ã…ngstrÃ¶m Oy',country:'Finland',email:'seller@example.test',iban:'FI21 1234 5600 0007 85',bic:'NDEAFIHH'};
      const logoCanvas=document.createElement('canvas');logoCanvas.width=80;logoCanvas.height=80;const logoCtx=logoCanvas.getContext('2d');logoCtx.fillStyle='#7653ec';logoCtx.fillRect(0,0,80,80);logoCtx.fillStyle='#ffffff';logoCtx.fillRect(18,18,44,44);benchOrg.logoData=logoCanvas.toDataURL('image/png');
      for(const count of [1,30,100]){
        const doc=model.makeDocument(workspace,'invoice');doc.documentLanguage='fi';doc.number=`PERF-${count}`;doc.issueDate='2026-03-04';doc.dueDate='2026-03-15';doc.currency='EUR';doc.client={...model.emptyClient(),name:'Î‘Î¸Î®Î½Î± ÐšÐ¸Ñ—Ð²',country:'Finland'};doc.notes='Performance fixture with selectable searchable footer note.';doc.terms='Payment due within 14 days';
        doc.lines=Array.from({length:count},(_,index)=>({...model.emptyLine(),id:`perf-${count}-${index}`,description:`Long item ${String(index+1).padStart(3,'0')} searchable scope detail ${'with extended specification '.repeat(index===0?5:1)}`,quantity:1,unit:'pcs',price:15,taxRate:25.5,discount:0}));
        doc.fieldVisibility={...doc.fieldVisibility,notes:true,paymentTerms:true,bankBarcode:true,virtualBankBarcode:true,epcQr:true};doc.paymentReference={scheme:'iso11649',value:'RF09868516259619897'};doc.sepaRemittanceMode='rf';doc.sepaPaymentMessage='';
        if(count===30)doc.signature={enabled:true,size:'medium',position:'below-notes',strokes:[[{x:.05,y:.8},{x:.3,y:.2},{x:.55,y:.75},{x:.95,y:.25}]]};
        const oldStarted=performance.now(),oldPages=renderDocumentPages(doc,benchOrg,'entrepreneur',null,'fi-FI',workspace.settings),oldBlob=legacyRasterPdf(oldPages),legacyMs=performance.now()-oldStarted;
        const newStarted=performance.now(),blob=await generatePdf(doc,benchOrg,'entrepreneur','fi-FI',workspace.settings),exportMs=performance.now()-newStarted,bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));
        const totals=model.calculateDocument(doc);longRuns.push({count,legacyBytes:oldBlob.size,legacyMs,pdfBytes:blob.size,exportMs,pdfBase64:btoa(binary),financialTotal:totals.total,formattedTotal:model.formatMoney(totals.total,'EUR','fi-FI')});
      }
      CanvasRenderingContext2D.prototype.fillText=originalFill;HTMLCanvasElement.prototype.toDataURL=originalData;
      return {pdfs:answer,longRuns};
    }""", {"locales": LOCALES, "kinds": KINDS})
    results = pdf_acceptance["pdfs"]

    preview_id = page.evaluate("""async()=>{
      const db=await import('./src/db.js'),model=await import('./src/model.js');
      const ws=await db.readWorkspace(localStorage.getItem('invoicepico_active'));
      ws.settings.locale='fi-FI';ws.settings.defaultDocumentLanguage='fi';ws.org.country='Finland';
      const doc=model.makeDocument(ws,'invoice');doc.documentLanguage='de';doc.number='A4-PREVIEW-001';doc.issueDate='2026-03-04';doc.dueDate='2026-03-15';doc.currency='EUR';
      doc.client={...model.emptyClient(),name:'Unsaved German client'};
      doc.lines=[{...model.emptyLine(),id:'a4-preview-line',description:'CafÃ© Ã…ngstrÃ¶m',quantity:1,unit:'pcs',price:125,taxRate:0,discount:0}];
      ws.documents.push(doc);await db.writeWorkspace(ws);return doc.id;
    }""")
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector("main#page-content")
    page.evaluate("id=>location.hash='#/app/doc/'+id", preview_id)
    page.wait_for_selector('[data-preview-canvas="editor"]')
    reveal_control(page.locator("[data-interface-language]").first).select_option("fi")
    preview = page.evaluate("""async()=>{
      const {formatDate,formatMoney}=await import('./src/model.js'),m=await import('./src/i18n.js');
      const canvas=document.querySelector('[data-preview-canvas="editor"]');
      return {type:m.t('Invoice','de'),date:formatDate('2026-03-04','fi-FI'),amount:formatMoney(125,'EUR','fi-FI'),expectedDate:formatDate('2026-03-04','fi-FI'),expectedAmount:formatMoney(125,'EUR','fi-FI'),documentLanguage:document.querySelector('#document-language')?.value,interfaceTitle:document.querySelector('.page-head h1')?.textContent.trim(),expectedInterfaceTitle:m.t('Invoice','fi'),previewLabel:canvas?.getAttribute('aria-label')};
    }""")
    assert preview["type"] == "Rechnung" and preview["documentLanguage"] == "de", f"Document labels did not stay German: {preview}"
    assert preview["date"] == preview["expectedDate"] and preview["amount"] == preview["expectedAmount"], f"Preview formatting did not use Finnish locale: {preview}"
    assert preview["interfaceTitle"] == preview["expectedInterfaceTitle"], f"The application interface did not remain Finnish: {preview}"
    assert "A4-PREVIEW-001" in preview["previewLabel"], f"A4 preview canvas did not represent the current document: {preview}"
    route = page.evaluate("location.hash")
    number = page.locator("[data-doc-field='number']")
    draft = page.locator("[data-line='0'][data-lfield='description']")
    reveal_control(draft).fill("Unsaved Finnish-interface draft")
    for locale in ["fi", "et", "de", "el", "uk", "en"]:
        reveal_control(page.locator("[data-interface-language]").first).select_option(locale)
        page.wait_for_timeout(80)
        assert page.evaluate("location.hash") == route, f"Language change lost the open editor route at {locale}"
        assert draft.input_value() == "Unsaved Finnish-interface draft", f"Language change lost unsaved line at {locale}"
        assert number.input_value() == "A4-PREVIEW-001", f"Language change altered invoice number at {locale}"
        assert page.locator("#document-language").input_value() == "de", f"Language change altered Document Language at {locale}"
        actual_doc_label=page.locator('[data-preview-canvas="editor"]').get_attribute('aria-label')
        assert "A4-PREVIEW-001" in actual_doc_label, f"The A4 document preview changed at {locale}: {actual_doc_label!r}"

    failures = [(row["locale"], row["kind"], row["failures"]) for row in results if row["failures"]]
    for row in results:
        pdf_bytes = base64.b64decode(row.pop("pdfBase64"))
        pdf_doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        extracted = pdf_doc[0].get_text()
        normalized = " ".join(extracted.split())
        seller_name = "".join(map(chr, [0x004d,0x00e1,0x006c,0x0061,0x0067,0x0061,0x0020,0x00c5,0x006e,0x0067,0x0073,0x0074,0x0072,0x00f6,0x006d,0x0020,0x004f,0x0079]))
        greek_ukrainian = "".join(map(chr, [0x0391,0x03b8,0x03ae,0x03bd,0x03b1,0x0020,0x041a,0x0438,0x0457,0x0432]))
        accented = "".join(map(chr,[0x0043,0x0061,0x0066,0x00e9,0x0020,0x00c5,0x006e,0x0067,0x0073,0x0074,0x0072,0x00f6,0x006d]))
        required = [row["number"], seller_name, greek_ukrainian, accented, "125,00 " + chr(0x20ac)]
        if row["kind"] not in ("payslip", "credit"):
            required.append("IBAN: FI21 1234 5600 0007 85")
        if row["kind"] == "credit":
            assert "IBAN:" not in normalized, f"{row['locale']}/credit contains payment instructions"
        extended_chars = ''.join(map(chr, [0x0104,0x0105,0x0116,0x0117,0x0141,0x0142,0x0143,0x0144,0x0130,0x0131,0x011e,0x011f,0x015e,0x015f,0x00df,0x00d5,0x00f5,0x0160,0x0161,0x017d,0x017e]))
        assert all(char in extracted for char in extended_chars), f'{row["locale"]}/{row["kind"]} missing extended Latin glyphs'
        for value in required:
            assert value in normalized, f"{row['locale']}/{row['kind']} searchable PDF missing {value!r}: {normalized!r}"
            assert pdf_doc[0].search_for(value), f"{row['locale']}/{row['kind']} PDF search did not locate visible {value!r}"
        assert "\ufffd" not in extracted, f"{row['locale']}/{row['kind']} PDF contains a replacement character"
        assert extracted.count(row["number"]) == 1, f"{row['locale']}/{row['kind']} document number was duplicated"
        assert pdf_doc.page_count == 1, f"Unexpected pages for short {row['kind']} PDF: {pdf_doc.page_count}"
        row["independentTextExtraction"] = True
        if row["kind"] == "invoice":
            preview_bytes = base64.b64decode(row.pop("previewPng").split(",", 1)[1])
            preview_path = out / f"preview-{row['locale']}.png"
            preview_path.write_bytes(preview_bytes)
            pdf_pix = pdf_doc[0].get_pixmap(matrix=fitz.Matrix(1240 / 595.28, 1240 / 595.28), alpha=False)
            pdf_image = np.frombuffer(pdf_pix.samples, dtype=np.uint8).reshape(pdf_pix.height, pdf_pix.width, pdf_pix.n)
            preview_image = cv2.imdecode(np.frombuffer(preview_bytes, dtype=np.uint8), cv2.IMREAD_COLOR)
            pdf_bgr = cv2.cvtColor(pdf_image, cv2.COLOR_RGB2BGR)
            old_doc = fitz.open(stream=base64.b64decode(row.pop("legacyPdfBase64")), filetype="pdf")
            old_pix = old_doc[0].get_pixmap(matrix=fitz.Matrix(1240 / 595.28, 1240 / 595.28), alpha=False)
            old_image = np.frombuffer(old_pix.samples, dtype=np.uint8).reshape(old_pix.height, old_pix.width, old_pix.n)
            old_bgr = cv2.cvtColor(old_image, cv2.COLOR_RGB2BGR)
            row["visualMeanAbsoluteDifference"] = float(cv2.absdiff(old_bgr, pdf_bgr).mean()) if old_bgr.shape == pdf_bgr.shape else None
            cv2.imwrite(str(out / f"searchable-pdf-{row['locale']}.png"), pdf_bgr)
            cv2.imwrite(str(out / f"legacy-raster-pdf-{row['locale']}.png"), old_bgr)
    long_runs = pdf_acceptance["longRuns"]
    for run in long_runs:
        pdf_doc = fitz.open(stream=base64.b64decode(run.pop("pdfBase64")), filetype="pdf")
        text = " ".join(" ".join(page.get_text().split()) for page in pdf_doc)
        assert pdf_doc.page_count >= 1
        assert f"PERF-{run['count']}" in text and f"Long item {run['count']:03d}" in text
        assert "Performance fixture with selectable searchable footer note." in text, f"{run['count']} line note not extracted: {text[-1600:]}"
        assert run["financialTotal"] > 0 and " ".join(run["formattedTotal"].split()) in text
        if run["count"] >= 30:
            assert pdf_doc.page_count > 1, f"{run['count']} line invoice should be paginated"
        run["pageCount"] = pdf_doc.page_count
        run["extractedTextBytes"] = len(text)
    assert not failures, f"Localized PDF failures: {failures[:12]}"
    assert not errors, f"Browser runtime errors: {errors}"
    assert len(results) == len(LOCALES)*len(KINDS)
    invoices = [row for row in results if row["kind"] == "invoice"]
    print(f"A.4 searchable PDF acceptance passed: {len(results)} PDFs, {len(LOCALES)} document languages, {len(KINDS)} document types, three invoice layouts. Finnish formatting locale remained independent of document labels. New PDF avg {sum(row['pdfBytes'] for row in results)/len(results):.0f} B / {sum(row['exportMs'] for row in results)/len(results):.1f} ms; legacy raster avg {sum(row['legacyPdfBytes'] for row in results)/len(results):.0f} B / {sum(row['legacyExportMs'] for row in results)/len(results):.1f} ms. Invoice visual diff vs legacy: mean {sum(row['visualMeanAbsoluteDifference'] for row in invoices if row['visualMeanAbsoluteDifference'] is not None)/len(invoices):.2f}/255. Long invoices: {[(run['count'],run['pageCount'],run['pdfBytes'],round(run['exportMs'],1),run['legacyBytes'],round(run['legacyMs'],1)) for run in long_runs]}. Captures: {out}")
    browser.close()
