"""Capture a cold-context startup failure without retrying or altering app state."""
import json,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent;results=[];output=sys.argv[1] if len(sys.argv)>1 else 'cold-start-diagnostic.json';assert Path(output).name==output and output.endswith('.json')
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 for index in range(10):
  context=b.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce');page=context.new_page();errors=[];console=[];requests=[];responses=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('console',lambda m:console.append(m.text) if m.type=='error' else None);page.on('requestfailed',lambda r:requests.append({'url':r.url,'failure':r.failure}));page.on('response',lambda r:responses.append({'status':r.status,'url':r.url}) if r.status>=400 else None)
  page.goto('http://127.0.0.1:8766/InvoicePico/',wait_until='networkidle')
  try:page.wait_for_selector('[data-interface-language]',timeout=10000);passed=True
  except Exception:passed=False
  result={'index':index,'passed':passed,'pageErrors':errors,'consoleErrors':console,'failedRequests':requests,'badResponses':responses};results.append(result);print(result,flush=True)
  if not passed:
   result['body']=page.locator('body').inner_text();page.screenshot(path=str(HERE/'cold-start-failure.png'));print('BODY',result['body'],flush=True)
  context.close()
  if not passed:break
 b.close()
(HERE/output).write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
