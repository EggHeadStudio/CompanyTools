"""A.4 document-language, formatting-locale and localized PDF acceptance."""
import base64
import os
import tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.environ.get("INVOICEPICO_TEST_URL", "http://127.0.0.1:8766/InvoicePico/")
EDGE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")
LOCALES = ["en", "fi", "et", "de", "es", "tr", "el", "uk"]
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
    page.locator('[data-action="open-demo"][data-plan="entrepreneur"]').click()
    page.wait_for_selector("main#page-content")
    out = Path(tempfile.gettempdir()) / "invoicepico-a4-pdf"
    out.mkdir(exist_ok=True)

    results = page.evaluate("""async ({locales,kinds})=>{
      const {readWorkspace}=await import('./src/db.js');
      const model=await import('./src/model.js'), i18n=await import('./src/i18n.js');
      const {generatePdf}=await import('./src/pdf.js');
      const workspace=await readWorkspace(localStorage.getItem('invoicepico_active'));
      workspace.org={...workspace.org,name:'Málaga Ångström Oy',country:'Finland',email:'seller@example.test',iban:'FI21 1234 5600 0007 85',bic:'NDEAFIHH'};
      const originalFill=CanvasRenderingContext2D.prototype.fillText;
      const originalData=HTMLCanvasElement.prototype.toDataURL;
      let texts=[],images=[],capturePng=false;
      CanvasRenderingContext2D.prototype.fillText=function(value,...args){texts.push(String(value));return originalFill.call(this,value,...args)};
      HTMLCanvasElement.prototype.toDataURL=function(type,...args){if(type==='image/jpeg'&&capturePng){capturePng=false;images.push(originalData.call(this,'image/png'))}return originalData.call(this,type,...args)};
      const answer=[];
      for(const locale of locales)for(const kind of kinds){
        const doc=model.makeDocument(workspace,kind);doc.documentLanguage=locale;doc.number=`A4-${kind.toUpperCase()}-001`;doc.issueDate='2026-03-04';doc.dueDate='2026-03-15';doc.payPeriodStart='2026-03-01';doc.payPeriodEnd='2026-03-31';doc.currency='EUR';
        doc.client={...model.emptyClient(),name:'Αθήνα Київ',country:'Finland',email:'client@example.test'};
        if(kind==='payslip'){doc.employeeName='Αθήνα Київ';doc.earnings=[{id:'a4-pay',description:'Café Ångström • Αθήνα • Київ',amount:125}];doc.deductions=[]}
        else doc.lines=[{...model.emptyLine(),id:'a4-line',description:'Café Ångström • Αθήνα • Київ',quantity:1,unit:'pcs',price:125,taxRate:0,discount:0}];
        const totals=model.calculateDocument(doc),beforeCurrency=model.formatMoney(totals.total,'EUR','fi-FI'),beforeDate=model.formatDate(doc.issueDate,'fi-FI');
        const expectedLabel=kind==='payslip'?i18n.t('Gross pay',locale):i18n.t('Subtotal',locale),expectedType=i18n.t(model.KIND[kind],locale);
        texts=[];if(kind==='invoice')capturePng=true;const blob=await generatePdf(doc,workspace.org,workspace.plan,'fi-FI');const captured=[...texts];
        const row={locale,kind,total:totals.total,expectedTotal:beforeCurrency,expectedDate:beforeDate,expectedLabel,expectedType,number:doc.number,iban:workspace.org.iban,texts:captured,pdfBytes:blob.size};
        const errors=[];
        if(totals.total!==125)errors.push('financial total changed');
        if(!captured.includes(expectedLabel.toUpperCase())&&!captured.includes(expectedLabel))errors.push('document label');
        if(!captured.some(text=>text.includes(beforeCurrency)))errors.push('Finnish-formatted total');
        if(!captured.includes(beforeDate))errors.push('Finnish-formatted date');
        if(!captured.includes(doc.number))errors.push('document number');
        if(!captured.includes('EUR'))errors.push('currency code');
        if(!captured.includes(expectedType.toUpperCase())&&!captured.includes(expectedType))errors.push('document type label');
        if(kind!=='payslip'&&!captured.some(text=>text.includes(workspace.org.iban)))errors.push('payment details');
        if(!captured.some(text=>text.includes('Café'))||!captured.some(text=>text.includes('Ångström'))||!captured.some(text=>text.includes('Αθήνα'))||!captured.some(text=>text.includes('Київ')))errors.push('Unicode sample content');
        if(captured.some(text=>text.includes('�')))errors.push('replacement character');
        if(blob.size<3000)errors.push('PDF output size');
        if(locale==='de'&&kind==='invoice'&&(!captured.includes('RECHNUNG')||captured.includes('INVOICE')))errors.push('German labels mixed with English');
        row.failures=errors;answer.push(row);
        if(kind==='invoice'){
          row.png=images.pop();
          for(const layout of ['classic','modern','compact']){
            doc.brandingSnapshot={...doc.brandingSnapshot,plan:'entrepreneur',layout};texts=[];
            const layoutPdf=await generatePdf(doc,workspace.org,'entrepreneur','fi-FI');
            if(layoutPdf.size<3000)row.failures.push(`empty ${layout} PDF`);
          }
        }
      }
      CanvasRenderingContext2D.prototype.fillText=originalFill;HTMLCanvasElement.prototype.toDataURL=originalData;
      return answer;
    }""", {"locales": LOCALES, "kinds": KINDS})

    preview_id = page.evaluate("""async()=>{
      const db=await import('./src/db.js'),model=await import('./src/model.js');
      const ws=await db.readWorkspace(localStorage.getItem('invoicepico_active'));
      ws.settings.locale='fi-FI';ws.settings.defaultDocumentLanguage='fi';ws.org.country='Finland';
      const doc=model.makeDocument(ws,'invoice');doc.documentLanguage='de';doc.number='A4-PREVIEW-001';doc.issueDate='2026-03-04';doc.dueDate='2026-03-15';doc.currency='EUR';
      doc.client={...model.emptyClient(),name:'Unsaved German client'};
      doc.lines=[{...model.emptyLine(),id:'a4-preview-line',description:'Café Ångström',quantity:1,unit:'pcs',price:125,taxRate:0,discount:0}];
      ws.documents.push(doc);await db.writeWorkspace(ws);return doc.id;
    }""")
    page.reload(wait_until="domcontentloaded")
    page.wait_for_selector("main#page-content")
    page.evaluate("id=>location.hash='#/app/doc/'+id", preview_id)
    page.wait_for_selector('[data-preview-canvas="editor"]')
    page.locator("[data-interface-language]").first.select_option("fi")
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
    draft.fill("Unsaved Finnish-interface draft")
    for locale in ["fi", "et", "de", "el", "uk", "en"]:
        page.locator("[data-interface-language]").first.select_option(locale)
        page.wait_for_timeout(80)
        assert page.evaluate("location.hash") == route, f"Language change lost the open editor route at {locale}"
        assert draft.input_value() == "Unsaved Finnish-interface draft", f"Language change lost unsaved line at {locale}"
        assert number.input_value() == "A4-PREVIEW-001", f"Language change altered invoice number at {locale}"
        assert page.locator("#document-language").input_value() == "de", f"Language change altered Document Language at {locale}"
        actual_doc_label=page.locator('[data-preview-canvas="editor"]').get_attribute('aria-label')
        assert "A4-PREVIEW-001" in actual_doc_label, f"The A4 document preview changed at {locale}: {actual_doc_label!r}"

    failures = [(row["locale"], row["kind"], row["failures"]) for row in results if row["failures"]]
    for row in results:
        if row.get("png"):
            path = out / f"pdf-{row['locale']}.png"
            path.write_bytes(base64.b64decode(row.pop("png").split(",", 1)[1]))
    assert not failures, f"Localized PDF failures: {failures[:12]}"
    assert not errors, f"Browser runtime errors: {errors}"
    assert len(results) == 40
    print(f"A.4 PDF acceptance passed: {len(results)} PDFs, {len(LOCALES)} document languages, {len(KINDS)} document types, three invoice layouts. Finnish formatting locale remained independent of document labels. Preview captures: {out}")
    browser.close()
