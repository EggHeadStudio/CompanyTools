"""Rendered C.1 state coverage. Permission/estimate variants here are controlled mocks."""
import json, os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True,args=['--no-sandbox']);page=browser.new_page(viewport={'width':390,'height':1000},reduced_motion='reduce')
    page.goto(BASE,wait_until='domcontentloaded');page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="simple"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate("location.hash='#/app/settings'");page.wait_for_selector('#data-storage');page.wait_for_timeout(300)
    cases=page.evaluate('''async()=>{const h=await import('./src/storage-health.js'),i=await import('./src/i18n.js');let cases=0;
      const expect=(key,locale)=>{if(!document.querySelector('#data-storage').textContent.includes(i.t(key,locale)))throw new Error('Missing localized state '+locale+': '+key);cases++};
      for(const {code} of i.LANGUAGES){const selector=document.querySelector('[data-interface-language]');selector.value=code;selector.dispatchEvent(new Event('change',{bubbles:true}));
       h.markStorageClean();expect('Saved locally',code);h.markStorageDirty();expect('Unsaved changes',code);const done=h.trackStorageWrite();expect('Saving locally',code);done();h.markStorageClean();
       for(const [key,error] of [['Save failed',new DOMException('Synthetic','QuotaExceededError')],['Conflicting changes',Object.assign(new Error('Synthetic'),{code:'storage-conflict'})],['Unavailable',new DOMException('Synthetic','InvalidStateError')]]){h.storageFailure(error);expect(key,code)}
       for(const [key,api] of [['Granted',{persist:async()=>true}],['Not granted',{persist:async()=>false}],['Unsupported',{}],['Unknown',{persist:async()=>{throw new Error('Synthetic')}}]]){await h.requestStoragePersistence({navigator:{storage:api}});expect(key,code)}
       const stored={read:async()=>[]};await h.inspectStorage(stored,{indexedDB:{},navigator:{storage:{estimate:async()=>({usage:95,quota:100})}}});expect('High storage usage. Export a backup and review browser storage.',code);
       await h.inspectIntegrity([]);expect('No issues detected by these checks.',code);await h.inspectIntegrity([{id:'synthetic',paymentLedger:[{id:'orphan',type:'payment',invoiceId:'absent',amountMinorUnits:1,currency:'EUR'}]}]);expect('Review saved record links.',code);h.markIntegrityUnavailable();expect('Inspection unavailable',code);
       if(document.documentElement.scrollWidth>innerWidth)throw new Error('State overflow '+code);
      }return cases}''')
    out=Path(__file__).resolve().parents[1]/'docs'/'evidence'/'c1';out.mkdir(parents=True,exist_ok=True);(out/'localized-state-results.json').write_text(json.dumps({'cases':cases,'locales':23,'width':390,'permissionVariants':'controlled mocks'},indent=2),encoding='utf-8')
    print('PASS C.1 rendered localized states:',cases,'cases; 23 locales; controlled permission/estimate variants; no overflow')
    browser.close()
