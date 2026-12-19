import json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];sys.path.insert(0,str(ROOT/'tests'))
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import install,lang,READ
with sync_playwright() as p:
 b=p.chromium.launch(headless=True);c=b.new_context(viewport={'width':1440,'height':1000},reduced_motion='reduce',service_workers='block');page=c.new_page();install(page,'simple');lang(page,'en');before=page.evaluate(READ)
 source=(ROOT/'src/display-branding.js').read_text(encoding='utf-8').replace("product:'InvoicePico',family:'Company Tools',studio:'EggHeadStudio'","product:'ExampleProduct',family:'ExampleFamily',studio:'ExampleStudio'")
 page.route('**/src/display-branding.js',lambda route:route.fulfill(body=source,content_type='application/javascript'));page.reload(wait_until='networkidle');page.wait_for_selector('.stat-grid');after=page.evaluate(READ)
 def diff(a,b,p=''):
  if a==b:return []
  if isinstance(a,dict) and isinstance(b,dict):return [d for k in set(a)|set(b) for d in diff(a.get(k),b.get(k),p+'.'+k)]
  if isinstance(a,list) and isinstance(b,list) and len(a)==len(b):return [d for i,(x,y) in enumerate(zip(a,b)) for d in diff(x,y,p+f'[{i}]')]
  return [(p,a,b)]
 result=diff(before,after);print(json.dumps(result,ensure_ascii=False,indent=2));(Path(__file__).parent/'brand-probe-difference.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');c.close();b.close()
