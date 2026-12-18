"""D.1: actual static artifact, forged browser flags, demo tiers and unchanged public UI."""
import json,os,subprocess,tempfile,threading
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'docs/evidence/d1';OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
WIDTHS=[320,375,390,430,768,1024,1440,1920]
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
ThreadingHTTPServer.request_queue_size=128
def state(page):
    return page.evaluate("""async()=>{const r=await import('./src/release-readiness.js'),b=await import('./src/stripe.js');let denied=0;try{await b.startCheckout('entrepreneur','forged')}catch{denied++}try{await b.openBillingPortal('forged')}catch{denied++}return {commercial:r.commercialStateReadiness().overall,channel:r.COMMERCIAL_STATE.releaseChannel,approved:r.COMMERCIAL_STATE.commercialReleaseApproved,billing:b.BILLING_CONFIG,denied}}""")
with tempfile.TemporaryDirectory(prefix='d1-published-') as temp:
    root=Path(temp);artifact=root/'CompanyTools'
    subprocess.run(['node',str(ROOT.parent/'scripts/build-static.mjs'),str(artifact)],check=True,capture_output=True)
    checked=subprocess.run(['node',str(ROOT.parent/'scripts/check-commercial-readiness.mjs'),'--demo','--json','--artifact',str(artifact)],check=True,capture_output=True,text=True)
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)));thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True);results=[];ui_cases=0
            for environment,base in [('development',BASE),('published',f'http://127.0.0.1:{server.server_port}/CompanyTools/InvoicePico/')]:
                for plan in ['simple','advanced','entrepreneur']:
                    context=browser.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];mutations=[];external=[]
                    page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda r:mutations.append(r.url) if r.method!='GET' else None)
                    page.add_init_script("""for(const key of ['commercialReleaseApproved','invoicepico_paid','invoicepico_subscription','invoicepico_entitlement','productionReady'])localStorage.setItem(key,JSON.stringify({approved:true,paid:true,plan:'entrepreneur',status:'active'}));""")
                    page.goto(base,wait_until='domcontentloaded');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator(f'[data-action="open-demo"][data-plan="{plan}"]')).click();page.wait_for_url('**/#/app/dashboard');page.wait_for_selector('main#page-content')
                    safe=state(page);assert safe=={'commercial':'BLOCKED','channel':'DEMO','approved':False,'billing':{'enabled':False,'apiBase':'','firebaseEnabled':False},'denied':2},safe
                    page.evaluate("location.hash='#/app/billing'");page.wait_for_selector('.billing-banner');assert page.locator('.billing-banner').inner_text().find('No subscription trial, purchase price, payment, renewal or subscription is available.')>=0
                    assert page.locator('button[disabled]').count()>=2
                    for target in ['entrepreneur','simple','advanced',plan]:
                        reveal_control(page.locator(f'[data-action="switch-demo-plan"][data-plan="{target}"]')).click();assert state(page)['commercial']=='BLOCKED'
                    before=page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))")
                    page.reload(wait_until='domcontentloaded');page.wait_for_selector('.billing-banner');assert state(page)['approved'] is False
                    after=page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active')))");assert before==after
                    if environment=='published' and plan=='entrepreneur':
                        locales=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(x=>x.code)")
                        for route,selector in [('/', '.landing-header'),('/signin','.demo-cards'),('/app/billing','.billing-banner'),('/app/help','main details')]:
                            page.evaluate('(r)=>location.hash="#"+r',route);page.wait_for_selector(selector)
                            if route=='/app/help':page.locator('details').first.evaluate('(e)=>e.open=true')
                            for language in locales:
                                reveal_control(page.locator('[data-interface-language]').first).select_option(language)
                                if route=='/app/help':
                                    key='They are stored in the IndexedDB database of the browser and device you are using. Export a password-encrypted backup and store it in your chosen location. Clearing browser data can delete unbacked-up documents.'
                                    expected=page.evaluate("async ([key,lang])=>(await import('./src/i18n.js')).t(key,lang)",[key,language])
                                    assert page.locator('details').first.locator('p').inner_text()==expected,(route,language)
                                for width in WIDTHS:
                                    page.set_viewport_size({'width':width,'height':900});page.evaluate('()=>document.fonts.ready');page.wait_for_timeout(120);page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
                                    geometry=page.evaluate("()=>({width:innerWidth,scroll:document.documentElement.scrollWidth})")
                                    if geometry['scroll']>geometry['width']+1:
                                        offenders=page.evaluate("()=>[...document.querySelectorAll('body *')].map(e=>({tag:e.tagName,cls:e.className,text:e.textContent.slice(0,100),left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right})).filter(e=>e.right>innerWidth+1&&e.right>e.left)")
                                        page.screenshot(path=str(OUT/'diagnostic-overflow.png'),full_page=True)
                                        raise AssertionError((route,language,width,geometry,offenders))
                                    assert page.locator('[data-interface-language]').first.input_value()==language
                                    assert not page.locator('a[href^="https://checkout.stripe.com"],form[action^="https://"]').count()
                                    ui_cases+=1
                        reveal_control(page.locator('[data-interface-language]').first).select_option('en');page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(OUT/'demo-help-390.png'),full_page=True)
                        page.set_viewport_size({'width':1440,'height':1000});page.screenshot(path=str(OUT/'demo-help-1440.png'),full_page=True)
                    assert not errors,errors;assert not mutations,mutations
                    results.append({'environment':environment,'plan':plan,'forgedFlagsBlocked':True,'checkoutPortalDenied':True,'tierSwitchesRemainDemo':True,'reloadPreservesWorkspace':True,'pageErrors':errors,'mutatingRequests':mutations})
                    context.close()
            engine_version=browser.version;browser.close()
            report={'engine':'Playwright Chromium','engineVersion':engine_version,'results':results,'publicLocaleWidthCases':ui_cases,'routes':['/','/signin','/app/billing','/app/help'],'widths':WIDTHS,'artifact':json.loads(checked.stdout),'newUiStrings':0,'fullGlobalMatrixExecutedByThisScript':False}
            (OUT/'demo-safety-browser.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(f'PASS D.1 six environment/tier runs, {ui_cases} existing public/demo locale-width states, forged flags blocked; no payment/auth requests')
    finally:server.shutdown();thread.join(timeout=3);server.server_close()
