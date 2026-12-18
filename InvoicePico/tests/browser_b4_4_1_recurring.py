"""Recurring invoice acceptance: local drafts, schedule arithmetic, idempotency and tiers."""
import os, base64
import fitz
from ux_controls import reveal_control, wait_for_control
from playwright.sync_api import sync_playwright

BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
PLANS=('simple','advanced','entrepreneur')
WIDTHS=(320,375,390,430,768,1024,1440,1920)
LOCALES=('en','fi','et','sv','nb','da','de','es','tr','fr','it','nl','pl','pt-PT','pt-BR','uk','cs','sk','hu','ro','el','lt','lv')

with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    for plan in PLANS:
        context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce')
        page=context.new_page();errors=[];page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(BASE,wait_until='domcontentloaded');page.on('dialog',lambda dialog:dialog.accept());page.evaluate("location.hash='#/signin'")
        reveal_control(page.locator('[data-interface-language]')).select_option('en')
        reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click()
        page.wait_for_url('**/#/app/dashboard');page.wait_for_selector('main#page-content')
        page.evaluate("location.hash='#/app/recurring'");page.wait_for_selector('[data-action="new-recurring-template"]')
        reveal_control(page.locator('[data-action="new-recurring-template"]').first).click();form=page.locator('[data-form="recurring-template"]')
        reveal_control(form.locator('[name="templateName"]')).fill('Month-end support')
        reveal_control(form.locator('[name="customerId"]')).select_option(f'demo-{plan}-c2')
        reveal_control(form.locator('[name="frequency"]')).select_option('monthly')
        reveal_control(form.locator('[name="startDate"]')).fill('2027-01-31')
        reveal_control(form.locator('[name="dueDays"]')).fill('14')
        reveal_control(form.locator('[name="currency"]')).select_option('EUR')
        reveal_control(form.locator('[name="lineDescription"]')).fill('Monthly support')
        reveal_control(form.locator('[name="lineQuantity"]')).fill('2')
        reveal_control(form.locator('[name="linePrice"]')).fill('50')
        reveal_control(form.locator('[name="lineTax"]')).fill('25.5')
        assert '31 Jan 2027' in form.locator('[data-recurring-examples]').inner_text() or '31.01.2027' in form.locator('[data-recurring-examples]').inner_text() or '31/01/2027' in form.locator('[data-recurring-examples]').inner_text()
        reveal_control(form.locator('button[type="submit"]')).click();page.wait_for_selector('.recurring-template-card')
        state=page.evaluate('''async()=>{const db=await import('./src/db.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active'));return {id:ws.id,plan:ws.plan,documents:ws.documents.length,templates:ws.recurringTemplates.map(t=>({id:t.id,revision:t.revision,startDate:t.startDate,frequency:t.frequency,generated:t.generatedPeriods.length}))}}''')
        assert state['plan']==plan and len(state['templates'])==1 and state['templates'][0]['generated']==0 and state['documents']==(2 if plan=='simple' else 3),(plan,state)
        template_id=state['templates'][0]['id'];select=page.locator(f'[data-recurring-period="{template_id}"]');assert select.input_value()=='2027-01-31'
        reveal_control(page.locator(f'[data-action="review-recurring-invoice"][data-id="{template_id}"]')).click();assert '14 Feb 2027' in page.locator('#modal-root').inner_text()
        reveal_control(page.locator('[data-action="confirm-recurring-generation"]')).click();page.wait_for_url('**/app/doc/**');first_id=page.url.rsplit('/',1)[1]
        page.wait_for_selector('[data-doc-field="issueDate"]');assert page.locator('[data-doc-field="issueDate"]').input_value()=='2027-01-31';assert page.locator('[data-doc-field="dueDate"]').input_value()=='2027-02-14';assert page.locator('[data-doc-field="status"]').input_value()=='draft'
        before=page.evaluate('''async(id)=>{const db=await import('./src/db.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active')),invoice=ws.documents.find(d=>d.id===id);return {total:invoice.lines.reduce((s,l)=>s+Number(l.quantity)*Number(l.price),0),source:invoice.recurringSource,template:ws.recurringTemplates[0]}}''',first_id)
        assert before['source']['periodDate']=='2027-01-31' and before['source']['templateId']==template_id
        pdf=page.evaluate('''async(id)=>{const db=await import('./src/db.js'),{generatePdf}=await import('./src/pdf.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active')),doc=ws.documents.find(x=>x.id===id),blob=await generatePdf(doc,doc.sellerSnapshot||ws.org,ws.plan,'en-GB',ws.settings),bytes=new Uint8Array(await blob.arrayBuffer());let binary='';for(let i=0;i<bytes.length;i+=8192)binary+=String.fromCharCode(...bytes.subarray(i,i+8192));return {number:doc.number,pdf:btoa(binary)}}''',first_id)
        pdfdoc=fitz.open(stream=base64.b64decode(pdf['pdf']),filetype='pdf');pdftext=' '.join(pdfdoc[0].get_text().split())
        assert pdfdoc.page_count>=1 and pdf['number'] in pdftext and 'Monthly support' in pdftext,(plan,pdftext)
        race=page.evaluate('''async({templateId,period,revision})=>{const db=await import('./src/db.js'),id=localStorage.getItem('invoicepico_active'),first=await db.readWorkspace(id);const results=await Promise.all([db.generateRecurringInvoice(id,templateId,period,revision),db.generateRecurringInvoice(id,templateId,period,revision)]),latest=await db.readWorkspace(id);return {ids:results.map(r=>r.invoice.id),idempotent:results.map(r=>r.idempotent),periodDocs:latest.documents.filter(d=>d.recurringSource?.templateId===templateId&&d.recurringSource.periodDate===period).length,numberCount:latest.documents.filter(d=>d.number===results[0].invoice.number).length}}''',{'templateId':template_id,'period':'2027-01-31','revision':before['template']['revision']})
        assert race['ids']==[first_id,first_id] and race['periodDocs']==1 and race['numberCount']==1,(plan,race)
        page.evaluate("location.hash='#/app/recurring'");page.wait_for_selector(f'[data-recurring-period="{template_id}"]');assert page.locator(f'[data-recurring-period="{template_id}"]').input_value()=='2027-02-28'
        reveal_control(page.locator(f'[data-action="edit-recurring-template"][data-id="{template_id}"]')).click();edit=page.locator('[data-form="recurring-template"]');reveal_control(edit.locator('[name="linePrice"]')).fill('75');reveal_control(edit.locator('button[type="submit"]')).click();page.wait_for_selector('.recurring-template-card')
        after_edit=page.evaluate('''async({templateId,invoiceId})=>{const db=await import('./src/db.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active'));return {old:ws.documents.find(d=>d.id===invoiceId),template:ws.recurringTemplates.find(t=>t.id===templateId)}}''',{'templateId':template_id,'invoiceId':first_id})
        assert after_edit['old']['lines'][0]['price']==50 and after_edit['template']['lines'][0]['price']==75,(plan,after_edit)
        reveal_control(page.locator(f'[data-action="review-recurring-invoice"][data-id="{template_id}"]')).click();reveal_control(page.locator('[data-action="confirm-recurring-generation"]')).click();page.wait_for_url('**/app/doc/**');second_id=page.url.rsplit('/',1)[1]
        second=page.evaluate('''async(id)=>{const db=await import('./src/db.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active')),d=ws.documents.find(x=>x.id===id);return {price:d.lines[0].price,date:d.issueDate,due:d.dueDate,status:d.status}}''',second_id)
        assert second=={'price':75,'date':'2027-02-28','due':'2027-03-14','status':'draft'},(plan,second)
        source=page.locator('[href^="#/app/recurring/"]');assert source.count()>=1
        page.evaluate("location.hash='#/app/recurring'");page.wait_for_selector(f'[data-action="pause-recurring-template"][data-id="{template_id}"]')
        reveal_control(page.locator(f'[data-action="pause-recurring-template"][data-id="{template_id}"]')).click();page.wait_for_selector(f'[data-action="resume-recurring-template"][data-id="{template_id}"]');assert page.locator(f'[data-action="review-recurring-invoice"][data-id="{template_id}"]').count()==0
        reveal_control(page.locator(f'[data-action="resume-recurring-template"][data-id="{template_id}"]')).click();page.wait_for_selector(f'[data-action="pause-recurring-template"][data-id="{template_id}"]')
        for locale in LOCALES:
            reveal_control(page.locator('[data-interface-language]')).select_option(locale);page.wait_for_timeout(20);assert page.locator('h1').inner_text()==page.evaluate("locale=>import('./src/i18n.js').then(m=>m.t('Recurring invoices',locale))",locale),(plan,locale,page.locator('h1').inner_text());assert page.locator(f'[data-recurring-period="{template_id}"]').count()==1,(plan,locale)
        reveal_control(page.locator(f'[data-action="review-recurring-invoice"][data-id="{template_id}"]')).click();page.evaluate('''async(id)=>{const db=await import('./src/db.js');await db.updateRecurringTemplateStatus(localStorage.getItem('invoicepico_active'),id,'paused')}''',template_id);reveal_control(page.locator('[data-action="confirm-recurring-generation"]')).click();page.wait_for_selector('.toast');stale=page.evaluate('''async(id)=>{const db=await import('./src/db.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active'));return {periods:ws.documents.filter(d=>d.recurringSource?.templateId===id).map(d=>d.recurringSource.periodDate).sort(),status:ws.recurringTemplates.find(t=>t.id===id).status}}''',template_id);assert stale['periods']==['2027-01-31','2027-02-28'] and stale['status']=='paused',(plan,stale)
        reveal_control(page.locator(f'[data-action="resume-recurring-template"][data-id="{template_id}"]')).click();page.wait_for_selector(f'[data-action="pause-recurring-template"][data-id="{template_id}"]')
        for width in WIDTHS:
            page.set_viewport_size({'width':width,'height':900});page.wait_for_timeout(30);assert page.evaluate('document.documentElement.scrollWidth <= window.innerWidth + 1'),(plan,width,'recurring page overflow')
        reveal_control(page.locator(f'[data-action="archive-recurring-template"][data-id="{template_id}"]')).click();page.wait_for_selector('.archived-recurring');assert 'Month-end support' in page.locator('.archived-recurring').inner_text() and page.locator('.archived-recurring a[href^="#/app/doc/"]').count()>=2
        page.evaluate(f"location.hash='#/app/doc/{first_id}'");wait_for_control(page,f'[data-action="save-doc-as-recurring"][data-id="{first_id}"]');reveal_control(page.locator(f'[data-action="save-doc-as-recurring"][data-id="{first_id}"]')).click();copy_form=page.locator('[data-form="recurring-template"]');reveal_control(copy_form.locator('[name="templateName"]')).fill('Copied invoice template');reveal_control(copy_form.locator('[name="startDate"]')).fill('2027-06-30');reveal_control(copy_form.locator('button[type="submit"]')).click();page.wait_for_timeout(300)
        copied=page.evaluate('''async(id)=>{const db=await import('./src/db.js'),ws=await db.readWorkspace(localStorage.getItem('invoicepico_active')),template=ws.recurringTemplates.find(item=>item.name==='Copied invoice template'),source=ws.documents.find(item=>item.id===id);return {template,source}}''',first_id)
        assert copied['template']['sourceDocumentId']==first_id and copied['template']['lines'][0]['description']==copied['source']['lines'][0]['description'] and copied['template']['customerId']==copied['source']['clientId'] and copied['template']['startDate']=='2027-06-30',(plan,copied)
        assert not errors,(plan,errors)
        print(f'PASS {plan}: manual A4 invoice drafts and searchable PDF, month-end periods, template update history, concurrent duplicate prevention, pause/resume/archive history, localized title in 23 locales, 8 widths')
        context.close()
    browser.close()
