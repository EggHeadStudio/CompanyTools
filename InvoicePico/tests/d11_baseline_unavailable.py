"""Reproduce the untranslated tier refusal from the exact committed D.1 runtime."""
import io, json, subprocess, tarfile, tempfile, threading
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright
REPO=Path(__file__).resolve().parents[2];OUT=REPO/'InvoicePico/docs/evidence/d1_1'
BASELINE='3f6188c1aacfbfbb0283e9577436082c5787a237'
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with tempfile.TemporaryDirectory(prefix='d11-exact-baseline-') as tmp:
 root=Path(tmp).resolve();assert root.parent==Path(tempfile.gettempdir()).resolve()
 names=['InvoicePico/src','InvoicePico/assets','InvoicePico/index.html','InvoicePico/styles.css','InvoicePico/sw.js','InvoicePico/manifest.webmanifest','CompanyToolsCore/src']
 data=subprocess.check_output(['git','archive',BASELINE,*names],cwd=REPO)
 with tarfile.open(fileobj=io.BytesIO(data)) as archive:archive.extractall(root,filter='data')
 server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
 try:
  with sync_playwright() as p:
   b=p.chromium.launch();page=b.new_page(viewport={'width':390,'height':844},service_workers='block');page.goto(f'http://127.0.0.1:{server.server_port}/InvoicePico/');page.locator('[data-interface-language]').select_option('fi');page.evaluate("location.hash='#/signin'");page.locator('[data-action="open-demo"][data-plan="simple"]').click();page.wait_for_url('**/#/app/dashboard');page.locator('.mobile-nav [href="#/app/documents"]').first.click();page.wait_for_selector('[data-action="new-doc"][data-kind="payslip"]');page.locator('[data-action="new-doc"][data-kind="payslip"]').click();toast=page.locator('.toast').inner_text();assert toast=='Payroll statement is available in a higher preview plan. Open Plans & billing to explore it.';page.screenshot(path=str(OUT/'before-tier-refusal-fi.png'));report={'commit':BASELINE,'exactArchivedRuntime':True,'uiLanguage':'fi','actualToast':toast,'applicationKeyCount':page.evaluate("async()=>(await import('./src/i18n.js')).TRANSLATION_SOURCE_KEYS.length"),'route':page.evaluate('location.hash')};assert report['applicationKeyCount']==1166;(OUT/'before-tier-refusal.json').write_text(json.dumps(report,indent=2),encoding='utf-8');b.close();print('REPRODUCED exact baseline: English refusal in Finnish UI, 1166-key committed runtime')
   # Independently reproduce a recovery click lost on field blur in committed code.
   b=p.chromium.launch();page=b.new_page(viewport={'width':390,'height':844},service_workers='block',reduced_motion='reduce');dialogs=[];page.on('dialog',lambda d:(dialogs.append(d.message),d.accept()));page.goto(f'http://127.0.0.1:{server.server_port}/InvoicePico/');page.locator('[data-interface-language]').select_option('en');page.evaluate("location.hash='#/signin'");page.locator('[data-action="open-demo"][data-plan="simple"]').click();page.wait_for_url('**/#/app/dashboard');page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#settings-form');page.wait_for_timeout(500)
   page.evaluate("async()=>{const db=await import('./src/db.js'),w=await db.readWorkspace(localStorage.getItem('invoicepico_active'));w.org.city='New stored city';await db.writeWorkspace(w)}")
   page.locator('#settings-form [name="city"]').fill('Unsaved city');page.evaluate("async()=>(await import('./src/storage-health.js')).storageFailure(Object.assign(new Error('Synthetic conflict'),{code:'storage-conflict'}))")
   page.evaluate("""()=>{window.__recoveryEvents=[];for(const kind of ['pointerdown','click','change'])document.addEventListener(kind,e=>{if(kind==='change'){const button=document.querySelector('[data-action=reload-stored-workspace]');setTimeout(()=>window.__recoveryEvents.push({kind,originalButtonConnected:button.isConnected}),0)}else window.__recoveryEvents.push({kind,action:e.target.closest('[data-action]')?.dataset.action})},true)}""")
   page.locator('[data-action="reload-stored-workspace"]').click();page.wait_for_timeout(300)
   report=page.evaluate("""async()=>({ui:document.querySelector('#settings-form [name=city]').value,stored:(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))).org.city,events:window.__recoveryEvents})""");report.update({'commit':BASELINE,'exactArchivedRuntime':True,'dialogs':dialogs})
   assert report['ui']=='Unsaved city' and report['stored']=='New stored city' and not dialogs
   assert any(e.get('originalButtonConnected') is False for e in report['events'])
   assert any(e.get('action')=='reload-stored-workspace' and e['kind']=='pointerdown' for e in report['events'])
   assert not any(e.get('action')=='reload-stored-workspace' and e['kind']=='click' for e in report['events'])
   (OUT/'before-storage-recovery-click.json').write_text(json.dumps(report,indent=2),encoding='utf-8');page.screenshot(path=str(OUT/'before-storage-recovery-click.png'));b.close();print('REPRODUCED exact baseline: blur replaces recovery button between pointerdown and click')
 finally:server.shutdown();thread.join(timeout=3);server.server_close()
