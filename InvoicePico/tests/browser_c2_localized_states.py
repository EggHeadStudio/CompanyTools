"""Actual encrypted exports plus controlled worker-error UI branches in all 23 locales."""
import json,os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
ROOT=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True);page=browser.new_page(viewport={'width':390,'height':1000},accept_downloads=True)
    startup_errors=[];failed_requests=[]
    page.on('pageerror',lambda e:startup_errors.append(str(e)))
    page.on('requestfailed',lambda r:failed_requests.append({'url':r.url,'failure':r.failure}))
    try:
        page.goto(BASE);reveal_control(page.locator('[data-interface-language]')).select_option('en')
    except Exception:
        diagnostics=ROOT/'docs/evidence/d1_1';diagnostics.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=str(diagnostics/'c2-startup-failure.png'),full_page=True)
        (diagnostics/'c2-startup-failure.json').write_text(json.dumps({'url':page.url,'errors':startup_errors,'failedRequests':failed_requests,'body':page.locator('body').inner_text()},indent=2),encoding='utf-8')
        raise
    page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="simple"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate("location.hash='#/app/backups'");page.wait_for_selector('#backup-file')
    locales=page.evaluate("async()=>(await import('./src/i18n.js')).LANGUAGES.map(l=>l.code)");cases=0
    translate=lambda key,locale:page.evaluate("async x=>(await import('./src/i18n.js')).t(x.key,x.locale)",{'key':key,'locale':locale})
    for locale in locales:
        reveal_control(page.locator('[data-interface-language]')).select_option(locale);reveal_control(page.locator('#backup-export-password')).fill('C2 localized real export password');reveal_control(page.locator('#backup-export-confirm')).fill('C2 localized real export password')
        with page.expect_download():
            reveal_control(page.locator('[data-form="backup-export"] button[value="download"]')).click();expected=translate('Preparing backup',locale)
            assert page.locator('[data-backup-status]').inner_text() in (expected,translate('Encrypted file prepared. Download requested.',locale))
        expected=translate('Encrypted file prepared. Download requested.',locale);page.wait_for_function("s=>document.querySelector('[data-backup-status]')?.textContent===s",arg=expected);cases+=1
    page.wait_for_function("async()=>(await import('./src/storage-health.js')).storageHealth().pendingWrites===0");before=page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())")
    page.evaluate("""()=>{const Native=Worker;window.Worker=class{constructor(...args){if(!window.__c2Error)return new Native(...args)}postMessage(){setTimeout(()=>this.onmessage?.({data:{error:{code:window.__c2Error}}}),40)}terminate(){}}} """)
    codes=['backup-auth','backup-invalid','backup-unsupported','backup-limit','backup-links','backup-financial','backup-manifest','backup-content','backup-capability']
    for locale in locales:
        reveal_control(page.locator('[data-interface-language]')).select_option(locale)
        for code in codes:
            page.evaluate('code=>window.__c2Error=code',code);reveal_control(page.locator('#backup-file')).set_input_files({'name':'synthetic.ipbackup','mimeType':'application/json','buffer':b'{}'});reveal_control(page.locator('#backup-import-password')).fill('synthetic-only-password');reveal_control(page.locator('[data-form="backup-import"] button[type="submit"]')).click();expected=page.evaluate("async x=>{const u=await import('./src/backup-ui.js'),i=await import('./src/i18n.js');return i.t(u.BACKUP_ERROR_KEYS[x.code],x.locale)}",{'code':code,'locale':locale});page.wait_for_function("s=>document.querySelector('[data-backup-status]')?.textContent===s",arg=expected)
            assert not page.locator('[data-action="confirm-backup-restore"]').count();assert not page.evaluate('document.documentElement.scrollWidth>innerWidth');cases+=1
    assert page.evaluate("async()=>JSON.stringify(await (await import('./src/db.js')).listWorkspaces())")==before
    out=ROOT/'docs/evidence/c2';out.mkdir(parents=True,exist_ok=True);(out/'localized-state-results.json').write_text(json.dumps({'cases':cases,'locales':23,'realEncryptedExports':23,'workerErrorVariants':'controlled mocks; real authentication/tamper/abort failures tested separately'},indent=2),encoding='utf-8');print('PASS C.2 localized states:',cases);browser.close()
