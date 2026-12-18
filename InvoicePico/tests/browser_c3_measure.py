"""Repeatable local, unthrottled Chromium measurements; not physical-device benchmarks."""
import json,os,statistics,time
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('C3_MEASURE_OUTPUT',str(ROOT/'docs/evidence/c3')));OUT.mkdir(parents=True,exist_ok=True)
SOURCE=Path(os.environ.get('C3_MEASURE_SOURCE',str(ROOT)))
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
LABEL=os.environ.get('C3_MEASURE_LABEL','baseline')
samples=[]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox'])
    for _ in range(3):
        context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:errors.append(f'HTTP {r.status} {r.url}') if r.status>=400 else None)
        start=time.perf_counter();page.goto(BASE,wait_until='networkidle');assert not errors,errors
        try:reveal_control(page.locator('[data-interface-language]').first).wait_for(timeout=15000)
        except Exception:
            print({'url':page.url,'errors':errors,'body':page.locator('body').inner_text()[:1000]},flush=True);raise
        cold=(time.perf_counter()-start)*1000
        page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard')
        start=time.perf_counter();page.evaluate("location.hash='#/app/settings'");reveal_control(page.locator('#data-storage')).wait_for();page.wait_for_function("document.querySelector('#data-storage')?.textContent.length>100");nav=(time.perf_counter()-start)*1000
        measured=page.evaluate("""async()=>{const i=await import('./src/i18n.js'),d=await import('./src/db.js');let s=performance.now();for(let n=0;n<100;n++)for(const l of i.LANGUAGES)i.t('Page {page} of {total}',l.code,{page:1,total:2});const localizationMs=performance.now()-s;s=performance.now();await d.checkStorageHealth();return {localization2300LookupsMs:localizationMs,storageHealthMs:performance.now()-s,heapBytes:performance.memory?.usedJSHeapSize??null}}""")
        measured['localizationFreshModuleImportMs']=page.evaluate("""()=>new Promise((resolve,reject)=>{const source=`const started=performance.now();import(${JSON.stringify(new URL('./src/i18n.js',location.href).href)}).then(()=>postMessage(performance.now()-started))`;const url=URL.createObjectURL(new Blob([source],{type:'text/javascript'})),worker=new Worker(url,{type:'module'});worker.onmessage=e=>{worker.terminate();URL.revokeObjectURL(url);resolve(e.data)};worker.onerror=e=>{worker.terminate();URL.revokeObjectURL(url);reject(Error('Localization worker failed'))}})""")
        page.wait_for_function("navigator.serviceWorker.controller!==null");page.evaluate('()=>navigator.serviceWorker.ready');context.set_offline(True)
        start=time.perf_counter();page.reload(wait_until='networkidle');reveal_control(page.locator('#data-storage')).wait_for();offline=(time.perf_counter()-start)*1000
        samples.append({'coldLandingMs':round(cold,1),'settingsNavigationMs':round(nav,1),'offlineSettingsRestartMs':round(offline,1),**measured});context.close()
    browser.close()
files=list((SOURCE/'src').rglob('*.js'));core=SOURCE.parent/'CompanyToolsCore/src'
result={'label':LABEL,'method':'Three fresh isolated profiles, same local server/viewport, no CPU/network throttling; wall clock includes networkidle wait. Fresh-module worker import includes module fetch/parse/evaluation with browser caches warm, not pure catalog evaluation. Heap is optional main-context estimate, not peak.','samples':samples,'medians':{key:round(statistics.median(x[key] for x in samples),2) for key in samples[0] if samples[0][key] is not None},'applicationJsBytes':sum(f.stat().st_size for f in files),'vendorJsBytes':sum(f.stat().st_size for f in (SOURCE/'src/vendor').glob('*.js')),'sharedJsBytes':sum(f.stat().st_size for f in core.rglob('*.js')) if core.exists() else 0}
(OUT/f'performance-{LABEL}.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print(json.dumps(result['medians']),flush=True)
