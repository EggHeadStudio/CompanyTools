"""Browser test under restricted Chromium navigation: injects app into about:blank with a fake IndexedDB.
This verifies UI and calculation but NOT actual IndexedDB persistence or GitHub Pages routing.
"""
from pathlib import Path
import base64, re
from playwright.sync_api import sync_playwright
PROJECT=Path(__file__).resolve().parents[1]
JS=['model','db','backup','pdf','ocr','stripe','icons','app']
parts=[]
for name in JS:
    source=(PROJECT/'src'/f'{name}.js').read_text()
    source=re.sub(r'^import .*?;\s*$', '', source, flags=re.MULTILINE)
    source=re.sub(r'\bexport\s+(?=(?:const|let|var|function|class|async))','',source)
    if name=='icons':
        svg=(PROJECT/'assets'/'logo.svg').read_bytes()
        image='data:image/svg+xml;base64,'+base64.b64encode(svg).decode()
        source=source.replace('./assets/logo.svg',image)
    parts.append(source)
bundle='\n'.join(parts)
# stub IndexedDB with asynchronous request fulfillment
polyfill='''
const memory=new Map();const memoryLocal=new Map();
Object.defineProperty(window,'localStorage',{configurable:true,value:{getItem:k=>memoryLocal.get(k)||null,setItem:(k,v)=>memoryLocal.set(k,String(v)),removeItem:k=>memoryLocal.delete(k)}});
function requestResult(result,tx){const req={};setTimeout(()=>{req.result=result;req.onsuccess&&req.onsuccess({target:req});setTimeout(()=>tx.oncomplete&&tx.oncomplete(),0)},5);return req}
const fakeDB={objectStoreNames:{contains:k=>true},createObjectStore(k){},transaction(name,mode){const tx={objectStore(n){return{getAll:()=>requestResult([...memory.values()],tx),get:(id)=>requestResult(memory.get(id),tx),put:(x)=>{memory.set(x.id,x);return requestResult(x.id,tx)},delete:(id)=>{memory.delete(id);return requestResult(undefined,tx)}}}};return tx}};
Object.defineProperty(window,'indexedDB',{configurable:true,value:{open:()=>{const req={};setTimeout(()=>{req.result=fakeDB;req.onupgradeneeded?.();req.onsuccess?.()},6);return req}}});
'''
html=f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>{(PROJECT/"styles.css").read_text()}</style></head><body><div id="app"></div></body></html>'
with sync_playwright() as p:
    b=p.chromium.launch(headless=True,executable_path='/usr/bin/chromium', args=['--no-sandbox'])
    errors=[]
    context=b.new_context(viewport={'width':1440,'height':920}, device_scale_factor=1,accept_downloads=True)
    page=context.new_page()
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.set_content(html)
    page.add_script_tag(content=polyfill+'\n'+bundle)
    page.wait_for_timeout(600)
    print('LANDING H1',page.locator('h1').first.inner_text() if page.locator('h1').count() else None)
    page.screenshot(path='/mnt/data/invoicepico_landing.png',full_page=True)
    # call route through URL hash rather than navigate to external site
    page.get_by_role('link',name='Open demos').first.click()
    page.wait_for_timeout(450)
    print('SIGN IN',page.get_by_text('Welcome to InvoicePico.').count(),page.url)
    page.get_by_role('button',name='Advanced test workspace').click()
    page.wait_for_timeout(650)
    print('DASHBOARD',page.get_by_text('Good to see you.').count(),page.url)
    page.screenshot(path='/mnt/data/invoicepico_dashboard.png',full_page=True)
    page.get_by_role('button',name='New invoice').first.click()
    page.wait_for_timeout(500)
    print('EDITOR',page.get_by_text('Document details').count(),page.url)
    page.locator('[data-client-picker]').select_option('demo-advanced-c2')
    page.wait_for_timeout(300)
    page.locator('[data-line="0"][data-lfield="description"]').fill('Premium consulting service')
    page.locator('[data-line="0"][data-lfield="price"]').fill('123.45')
    page.locator('[data-line="0"][data-lfield="taxRate"]').fill('25.5')
    page.wait_for_timeout(800)
    print('TOTAL',page.locator('#editor-totals').inner_text()[:100])
    page.screenshot(path='/mnt/data/invoicepico_editor.png',full_page=True)
    pdf_info=page.evaluate('''async () => {let d=currentDoc();let data=await generatePdf(d,ws.org,ws.plan);return {size:data.size,type:data.type,number:d.number,errors:validateDocument(d,ws.org)}}''')
    print('PDF info',pdf_info)
    raw_pdf=page.evaluate('''async () => Array.from(new Uint8Array(await (await generatePdf(currentDoc(),currentDoc().sellerSnapshot||ws.org,ws.plan)).arrayBuffer()))''')
    Path('/mnt/data/invoicepico_test_invoice.pdf').write_bytes(bytes(raw_pdf))
    print('PDF saved for pdfinfo:',len(raw_pdf))
    long_pdf=page.evaluate('''async () => {const d=structuredClone(currentDoc());d.lines=Array.from({length:32},(_,i)=>({id:'line'+i,description:'Web application consultation phase '+(i+1)+' with full documentation and review',quantity:1,unit:'hours',price:85,taxRate:25.5,discount:0}));return Array.from(new Uint8Array(await (await generatePdf(d,ws.org,ws.plan)).arrayBuffer()))}''')
    Path('/mnt/data/invoicepico_test_long_invoice.pdf').write_bytes(bytes(long_pdf))
    print('LONG PDF bytes',len(long_pdf))
    page.evaluate("() => goto('/app/scan')")
    page.wait_for_timeout(300)
    page.locator('#scan-text').fill('Acme Ltd\nBusiness Avenue 10\ncontact@acme.com\nVAT GB123456789')
    page.get_by_role('button',name='Extract fields from text').click()
    print('SCAN',page.locator('[data-form="scanned-contact"] input[name="name"]').input_value())
    page.evaluate("() => goto('/app/backups')")
    page.wait_for_timeout(350)
    print('BACKUP',page.locator('[data-form="backup-export"]').count())
    page.evaluate("() => goto('/app/billing')")
    page.wait_for_timeout(350)
    print('BILLING',page.get_by_text('Explore the entire product.').count())
    print('ERRORS',errors[:20])
    # mobile separate browser with independent fake storage
    mc=b.new_context(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mp=mc.new_page();mp.set_content(html);mp.add_script_tag(content=polyfill+'\n'+bundle);mp.wait_for_timeout(500)
    mp.evaluate("() => goto('/signin')");mp.wait_for_timeout(350)
    mp.get_by_role('button',name='Entrepreneur test workspace').click();mp.wait_for_timeout(500)
    mp.screenshot(path='/mnt/data/invoicepico_mobile.png',full_page=True)
    print('MOBILE width overflow',mp.evaluate('document.documentElement.scrollWidth > window.innerWidth'))
    print('MOBILE nav',mp.locator('.mobile-nav a').count())
    mp.locator('[data-action="new-doc"][data-kind="payslip"]').last.click();mp.wait_for_timeout(650)
    print('PAYROLL editor',mp.get_by_text('Employee & pay period').count(), 'overflow',mp.evaluate('document.documentElement.scrollWidth > window.innerWidth'))
    mp.screenshot(path='/mnt/data/invoicepico_mobile_editor.png',full_page=True)
    mc.close();context.close();b.close()
