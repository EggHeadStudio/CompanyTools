"""Actual HTTP-served SW release change, interrupted offline update, retained data and backup."""
import base64,hashlib,io,json,os,re,subprocess,tempfile,threading,zipfile
import fitz
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_UPDATE_OUTPUT',str(ROOT/'docs/evidence/c4')));OUT.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='c4-update-') as temp:
    root=Path(temp);new_site=root/'new-site';old_site=root/'old-site';historical=root/'historical-source'
    subprocess.run(['node',str(ROOT.parent/'scripts/build-static.mjs'),str(new_site/'CompanyTools')],check=True,capture_output=True)
    # Serve real committed previous-release code first, not current code with only an old cache label.
    current_version=re.search(r"version:'([^']+)'",(ROOT/'src/app-config.js').read_text(encoding='utf-8')).group(1)
    candidates=subprocess.check_output(['git','rev-list','-n','12','HEAD','--','InvoicePico/src/app-config.js'],cwd=ROOT.parent,text=True).splitlines()
    baseline=next(commit for commit in candidates if re.search(r"version:'([^']+)'",subprocess.check_output(['git','show',commit+':InvoicePico/src/app-config.js'],cwd=ROOT.parent,text=True,encoding='utf-8')).group(1)!=current_version)
    archive=subprocess.run(['git','archive','--format=zip',baseline,'InvoicePico','CompanyToolsCore','scripts','.github/workflows/deploy.yml'],cwd=ROOT.parent,capture_output=True,check=True).stdout
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        for item in files.infolist():
            parts=Path(item.filename).parts
            if '..' in parts:raise ValueError('Unsafe archive path')
            take=len(parts)>1 and ((parts[0]=='InvoicePico' and (parts[1] in ('src','assets','locales') or item.filename in ('InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest'))) or (parts[0]=='CompanyToolsCore' and parts[1]=='src') or parts[0]=='scripts' or item.filename=='.github/workflows/deploy.yml')
            if take:files.extract(item,historical)
    subprocess.run(['node',str(historical/'scripts/build-static.mjs'),str(old_site/'CompanyTools')],check=True,capture_output=True)
    old_version=re.search(r"version:'([^']+)'",(historical/'InvoicePico/src/app-config.js').read_text(encoding='utf-8')).group(1)
    new_version=re.search(r"version:'([^']+)'",(ROOT/'src/app-config.js').read_text(encoding='utf-8')).group(1)
    assert old_version!=new_version,'Update acceptance requires an actual committed previous release'
    old_keys=int(subprocess.check_output(['node','--input-type=module','-e',f"import {{TRANSLATION_SOURCE_KEYS}} from '{(historical/'InvoicePico/src/i18n.js').as_uri()}';console.log(TRANSLATION_SOURCE_KEYS.length)"],text=True).strip())
    phase={'old':True,'unavailable':False}
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self,*args):pass
        def translate_path(self,path):
            self.directory=str(old_site if phase['old'] else new_site)
            return super().translate_path(path)
        def do_GET(self):
            if self.path.split('?')[0].endswith('/InvoicePico/sw.js'):
                if phase['unavailable']:self.send_error(503,'Synthetic interrupted update');return
                data=Path(self.translate_path(self.path.split('?')[0])).read_bytes();self.send_response(200);self.send_header('Content-Type','application/javascript');self.send_header('Cache-Control','no-store');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
            else:
                target=Path(self.translate_path(self.path.split('?')[0]))
                if not target.is_file():super().do_GET();return
                data=target.read_bytes();etag='"'+hashlib.sha256(data).hexdigest()+'"'
                # Valid, fresh HTTP caching reproduces stale unversioned static imports.
                if self.headers.get('If-None-Match')==etag:
                    self.send_response(304);self.send_header('ETag',etag);self.send_header('Cache-Control','public, max-age=3600');self.end_headers();return
                self.send_response(200);self.send_header('Content-Type',self.guess_type(str(target)));self.send_header('ETag',etag);self.send_header('Cache-Control','public, max-age=3600');self.send_header('Content-Length',str(len(data)));self.end_headers();self.wfile.write(data)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(root)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True);context=browser.new_context(reduced_motion='reduce');page=context.new_page();base=f'http://127.0.0.1:{server.server_port}/CompanyTools/InvoicePico/'
            page.goto(base);reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');page.wait_for_function('!!navigator.serviceWorker.controller');page.wait_for_function("version=>caches.keys().then(keys=>keys.includes('invoicepico-shell-v'+version))",arg=old_version)
            old_runtime=page.evaluate("async()=>({version:(await import('./src/app-config.js')).INVOICEPICO_CONFIG.version,keys:(await import('./src/i18n.js')).TRANSLATION_SOURCE_KEYS.length})");assert old_runtime=={'version':old_version,'keys':old_keys}
            before=page.evaluate("async()=>{const d=await import('./src/db.js');const w=await d.readWorkspace(localStorage.getItem('invoicepico_active'));return JSON.stringify(w)}")
            backup=page.evaluate("async()=>{const d=await import('./src/db.js'),b=await import('./src/backup.js'),w=await d.readWorkspace(localStorage.getItem('invoicepico_active'));return b.encryptBackup(w,'C4 synthetic update backup only')}")
            phase['old']=False;phase['unavailable']=True;context.set_offline(True)
            interrupted=page.evaluate("async()=>{const r=await navigator.serviceWorker.ready;try{await r.update();return 'completed'}catch{return 'network-unavailable'}}");assert interrupted=='network-unavailable'
            page.reload();page.wait_for_selector('main#page-content');assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))")==before
            phase['unavailable']=False;context.set_offline(False);page.evaluate("async()=>{const r=await navigator.serviceWorker.ready;await r.update()}")
            # Controller activation deliberately reloads the app. Retry only the known navigation boundary.
            import time
            deadline=time.monotonic()+30
            while True:
                try:
                    keys=page.evaluate('()=>caches.keys()')
                    if f'invoicepico-shell-v{new_version}' in keys and f'invoicepico-shell-v{old_version}' not in keys:break
                except Exception as error:
                    if 'Execution context was destroyed' not in str(error):raise
                if time.monotonic()>deadline:raise AssertionError('New cache did not activate')
                page.wait_for_timeout(100)
            page.wait_for_timeout(500);page.wait_for_selector('main#page-content')
            new_runtime=page.evaluate("async()=>({version:(await import('./src/app-config.js')).INVOICEPICO_CONFIG.version,keys:(await import('./src/i18n.js')).TRANSLATION_SOURCE_KEYS.length})")
            if new_runtime!={'version':new_version,'keys':1179}:
                (OUT/'update-diagnostic-before-fix.json').write_text(json.dumps({'baselineCommit':baseline,'staticHttpCache':'public, max-age=3600; content-based ETags','oldRuntime':old_runtime,'afterNewCacheActivation':new_runtime,'expected':{'version':new_version,'keys':1179},'result':'FAIL'},indent=2),encoding='utf-8')
            assert new_runtime=={'version':new_version,'keys':1179},new_runtime
            assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))")==before
            verified=page.evaluate("async text=>{const b=await import('./src/backup.js');return (await b.verifyBackup(text,'C4 synthetic update backup only')).version}",backup);assert verified==2
            context.set_offline(True);page.reload();page.wait_for_selector('main#page-content');core=page.evaluate("async()=>(await import('../CompanyToolsCore/src/v1/index.js')).CORE_VERSION");assert core=='1.0.0'
            offline_text=page.evaluate("async()=>{const {t}=await import('./src/i18n.js');return {customer:t('Clients','en'),storage:t('Local-first storage','fi'),chart:t('Recorded payments · last seven months · {currency}','fi',{currency:'USD'})}}")
            assert offline_text=={'customer':'Customers','storage':'Paikallinen tallennus','chart':'Kirjatut maksut · viimeiset seitsemän kuukautta · USD'},offline_text
            et_sv_offline=[]
            for locale,heading,customers in [('et','ARVE','Kliendid'),('sv','FAKTURA','Kunder')]:
                reveal_control(page.locator('[data-interface-language]').first).select_option(locale)
                assert customers in page.locator('body').inner_text()
                encoded=page.evaluate("""async locale=>{const db=await import('./src/db.js'),pdf=await import('./src/pdf.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active')),doc=structuredClone(w.documents.find(d=>d.kind==='invoice'));doc.documentLanguage=locale;const blob=await pdf.generatePdf(doc,doc.sellerSnapshot||w.org,w.plan,w.settings.locale,w.settings),bytes=new Uint8Array(await blob.arrayBuffer());let raw='';for(let i=0;i<bytes.length;i+=8192)raw+=String.fromCharCode(...bytes.subarray(i,i+8192));return btoa(raw)}""",locale)
                data=base64.b64decode(encoded);pdfdoc=fitz.open(stream=data,filetype='pdf');text=' '.join(p.get_text() for p in pdfdoc);assert heading in text,(locale,text)
                target=OUT/f'offline-{locale}.pdf';target.write_bytes(data);pdfdoc[0].get_pixmap().save(str(OUT/f'offline-{locale}.png'))
                assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))")==before
                assert page.evaluate("async text=>{const b=await import('./src/backup.js');return (await b.verifyBackup(text,'C4 synthetic update backup only')).version}",backup)==2
                et_sv_offline.append({'locale':locale,'actualUi':customers,'searchablePdfHeading':heading,'pdfPages':len(pdfdoc),'retainedDatabaseAndV2Backup':True})
            # Inspect the changed D141 consumers offline, not just version/key counts.
            reveal_control(page.locator('[data-interface-language]').first).select_option('en');page.evaluate("location.hash='#/app/billing'");page.wait_for_selector('.price-card')
            simple=page.locator('.price-card').nth(0).locator('.plan-list').inner_text();advanced=page.locator('.price-card').nth(1).locator('.plan-list').inner_text();entrepreneur=page.locator('.price-card').nth(2).locator('.plan-list').inner_text()
            for claim in ['Quotes and credit notes','Line and invoice discounts','Camera-assisted contact import']:assert claim in simple and claim not in advanced
            assert 'Invoice layout: Classic / Modern / Compact' in entrepreneur and 'Document layout previews' not in entrepreneur;assert 'Unlimited invoices and receipts' not in simple
            page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#settings-form');reveal_control(page.locator('#settings-form [name="iban"]'))
            assert "Enter the account holder's name, IBAN and BIC supplied by your bank. Account ownership is not verified." in page.locator('#settings-form').inner_text()
            assert 'Payment profile controls available reference types. It does not change language, currency or document layout.' in page.locator('#settings-form').inner_text()
            assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))) ")==before
            context.close();browser.close()
            (OUT/'service-worker-update.json').write_text(json.dumps({'baselineCommit':baseline,'staticHttpCache':'public, max-age=3600; content-based ETags','freshRuntimeAssets':True,'httpVersions':[old_version,new_version],'oldRuntime':old_runtime,'newRuntime':new_runtime,'offlineUpdate':interrupted,'oldCacheRetainsWorkingAppOffline':True,'newReleaseActivates':True,'oldCacheRemoved':True,'exactDatabaseRetained':True,'existingV2FileReadable':True,'coreOffline':core,'reviewedTranslationsOffline':offline_text,'etSvOfflineUiAndPdfs':et_sv_offline,'newPaymentExplanationsOffline':True,'correctedTierClaimsOffline':True},ensure_ascii=False,indent=2),encoding='utf-8');print('PASS actual committed-to-current interrupted HTTP service-worker update, data/backup retention, current payment/tier copy and final Core offline')
    finally:server.shutdown();thread.join(timeout=3);server.server_close()
