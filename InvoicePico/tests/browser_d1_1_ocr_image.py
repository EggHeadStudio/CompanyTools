"""Real bundled OCR on a generated card; browser synthetic camera, no hardware claim."""
import base64, json, os
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')))
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True,args=['--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream'])
 context=browser.new_context(permissions=['camera'],reduced_motion='reduce');page=context.new_page();requests=[];errors=[]
 page.on('request',lambda r:requests.append(r.url));page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate("location.hash='#/app/scan'")
 card=page.evaluate("""()=>{const c=document.createElement('canvas');c.width=1200;c.height=450;const g=c.getContext('2d');g.fillStyle='white';g.fillRect(0,0,c.width,c.height);g.fillStyle='black';g.font='48px Arial';['D11 Synthetic Studio','ocr@example.test','42 Test Street','00100 Helsinki','Finland'].forEach((s,i)=>g.fillText(s,70,75+i*70));return c.toDataURL('image/png').split(',')[1]}""")
 reveal_control(page.locator('[data-ocr-language]')).select_option('en')
 reveal_control(page.locator('[data-ocr-file]')).set_input_files({'name':'d11-synthetic-card.png','mimeType':'image/png','buffer':base64.b64decode(card)})
 page.wait_for_function("document.querySelector('#scan-text').value.includes('ocr@example.test')",timeout=120000)
 assert page.locator('[data-form="scanned-contact"] [name="email"]').input_value()=='ocr@example.test'
 initial=page.locator('#scan-text').input_value()
 for _ in range(4):reveal_control(page.locator('[data-action="rotate-scan"]')).click()
 page.wait_for_function("getComputedStyle(document.querySelector('.scan-image')).transform==='matrix(1, 0, 0, 1, 0, 0)'")
 assert page.locator('.scan-image').evaluate("e=>getComputedStyle(e).transform")=='matrix(1, 0, 0, 1, 0, 0)'
 reveal_control(page.locator('.scan-crop summary')).click();reveal_control(page.locator('[data-scan-crop="left"]')).fill('2')
 assert '2%' in page.locator('.scan-image').evaluate('e=>e.style.clipPath')
 reveal_control(page.locator('#scan-text')).fill('Before actual retry');reveal_control(page.locator('[data-action="retry-ocr"]')).click()
 page.wait_for_function("document.querySelector('#scan-text').value.includes('ocr@example.test')",timeout=120000)
 assert page.locator('[data-form="scanned-contact"] [name="email"]').input_value()=='ocr@example.test'
 reveal_control(page.locator('[data-action="retake-scan"]')).click();page.wait_for_function("document.querySelector('#scan-video').videoWidth>0")
 reveal_control(page.locator('[data-action="stop-camera"]')).click();assert page.locator('#scan-camera').is_hidden()
 reveal_control(page.locator('[data-action="start-camera"]')).click();page.wait_for_function("document.querySelector('#scan-video').videoWidth>0")
 old=page.locator('.scan-image').get_attribute('src');reveal_control(page.locator('[data-action="capture-camera"]')).click()
 page.wait_for_function("old=>document.querySelector('.scan-image')?.src!==old",arg=old)
 assert page.locator('#scan-camera').is_hidden()
 page.wait_for_function("/Check and correct|Recognition failed/.test(document.querySelector('.scan-progress')?.textContent||'')",timeout=120000)
 ocr=[u for u in requests if '/assets/tesseract/' in u];assert any('traineddata' in u for u in ocr)
 assert all(u.startswith(BASE) for u in ocr);assert not errors,errors
 result={'actualBundledOcrExtractedEmail':True,'rotationFourTurnsReturnsIdentity':True,'cropApplied':True,'actualRetryExtractedEmail':True,'syntheticBrowserCameraRetakeStopCapture':True,'physicalCamera':'NOT TESTED','ocrRequests':ocr,'initialRecognizedText':initial,'pageErrors':errors}
 (OUT/'ocr-image-actions.json').write_text(json.dumps(result,indent=2),encoding='utf-8');browser.close();print('PASS real OCR image/retry/crop/rotate and synthetic-browser camera controls')
