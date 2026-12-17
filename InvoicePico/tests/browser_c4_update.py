"""Actual HTTP-served SW release change, interrupted offline update, retained data and backup."""
import hashlib,io,json,subprocess,tempfile,threading,zipfile
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/c4';OUT.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='c4-update-') as temp:
    root=Path(temp);new_site=root/'new-site';old_site=root/'old-site';historical=root/'historical-source'
    subprocess.run(['node',str(ROOT.parent/'scripts/build-static.mjs'),str(new_site/'CompanyTools')],check=True,capture_output=True)
    # Serve real committed C.3 code first, not current code with only an old cache label.
    baseline=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT.parent,text=True).strip()
    archive=subprocess.run(['git','archive','--format=zip','HEAD','InvoicePico','CompanyToolsCore','scripts/build-static.mjs'],cwd=ROOT.parent,capture_output=True,check=True).stdout
    with zipfile.ZipFile(io.BytesIO(archive)) as files:
        for item in files.infolist():
            parts=Path(item.filename).parts
            if '..' in parts:raise ValueError('Unsafe archive path')
            take=len(parts)>1 and ((parts[0]=='InvoicePico' and (parts[1] in ('src','assets','locales') or item.filename in ('InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest'))) or (parts[0]=='CompanyToolsCore' and parts[1]=='src') or item.filename=='scripts/build-static.mjs')
            if take:files.extract(item,historical)
    subprocess.run(['node',str(historical/'scripts/build-static.mjs'),str(old_site/'CompanyTools')],check=True,capture_output=True)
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
            page.goto(base);page.locator('[data-interface-language]').select_option('en');page.evaluate("location.hash='#/signin'");page.locator('[data-action="open-demo"][data-plan="entrepreneur"]').click();page.wait_for_url('**/#/app/dashboard');page.wait_for_function('!!navigator.serviceWorker.controller');page.wait_for_function("caches.keys().then(keys=>keys.includes('invoicepico-shell-v0.9.35'))")
            old_runtime=page.evaluate("async()=>({version:(await import('./src/app-config.js')).INVOICEPICO_CONFIG.version,keys:(await import('./src/i18n.js')).TRANSLATION_SOURCE_KEYS.length})");assert old_runtime=={'version':'0.9.35','keys':1161}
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
                    if 'invoicepico-shell-v0.9.36' in keys and 'invoicepico-shell-v0.9.35' not in keys:break
                except Exception as error:
                    if 'Execution context was destroyed' not in str(error):raise
                if time.monotonic()>deadline:raise AssertionError('New cache did not activate')
                page.wait_for_timeout(100)
            page.wait_for_timeout(500);page.wait_for_selector('main#page-content')
            new_runtime=page.evaluate("async()=>({version:(await import('./src/app-config.js')).INVOICEPICO_CONFIG.version,keys:(await import('./src/i18n.js')).TRANSLATION_SOURCE_KEYS.length})")
            if new_runtime!={'version':'0.9.36','keys':1166}:
                (OUT/'update-diagnostic-before-fix.json').write_text(json.dumps({'baselineCommit':baseline,'staticHttpCache':'public, max-age=3600; content-based ETags','oldRuntime':old_runtime,'afterNewCacheActivation':new_runtime,'expected':{'version':'0.9.36','keys':1166},'result':'FAIL'},indent=2),encoding='utf-8')
            assert new_runtime=={'version':'0.9.36','keys':1166},new_runtime
            assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))")==before
            verified=page.evaluate("async text=>{const b=await import('./src/backup.js');return (await b.verifyBackup(text,'C4 synthetic update backup only')).version}",backup);assert verified==2
            context.set_offline(True);page.reload();page.wait_for_selector('main#page-content');core=page.evaluate("async()=>(await import('../CompanyToolsCore/src/v1/index.js')).CORE_VERSION");assert core=='1.0.0';context.close();browser.close()
            (OUT/'service-worker-update.json').write_text(json.dumps({'baselineCommit':baseline,'staticHttpCache':'public, max-age=3600; content-based ETags','freshRuntimeAssets':True,'httpVersions':['0.9.35','0.9.36'],'oldRuntime':old_runtime,'newRuntime':new_runtime,'offlineUpdate':interrupted,'oldCacheRetainsWorkingAppOffline':True,'newReleaseActivates':True,'oldCacheRemoved':True,'exactDatabaseRetained':True,'existingV2FileReadable':True,'coreOffline':core},indent=2),encoding='utf-8');print('PASS actual C.3-to-C.4 interrupted HTTP service-worker update, data/backup retention and final Core offline')
    finally:server.shutdown();thread.join(timeout=3);server.server_close()
