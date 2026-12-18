import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2];sys.path.insert(0,str(APP/'tests'))
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import install,go,lang,OUT
from ux_controls import reveal_control
with sync_playwright() as pw:
 edge=Path(r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe')
 b=pw.chromium.launch(headless=True,executable_path=str(edge) if edge.exists() else None);p=b.new_page(viewport={'width':320,'height':1000},reduced_motion='reduce');install(p);lang(p,'en');go(p,'/app/doc/credit','.editor-form');reveal_control(p.locator('a.btn[href="#/app/doc/invoice-issued"]')).scroll_into_view_if_needed()
 for locale in ['en','fi','et','sv','nb','da','de']:lang(p,locale)
 data=p.evaluate("""()=>({width:innerWidth,scrollWidth:document.documentElement.scrollWidth,nodes:[...document.querySelectorAll('body *')].filter(e=>e.getClientRects().length&&!e.closest('[data-document-content]')&&e.getBoundingClientRect().right>innerWidth+.5).map(e=>({tag:e.tagName,cls:e.className,text:e.textContent.slice(0,100),rect:e.getBoundingClientRect().toJSON(),position:getComputedStyle(e).position,overflow:getComputedStyle(e).overflow,minWidth:getComputedStyle(e).minWidth})).slice(-35)})""")
 p.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))');data['afterTwoFrames']=p.evaluate('document.documentElement.scrollWidth');p.evaluate('()=>document.fonts.ready');p.wait_for_timeout(150);data['afterFontSettle']=p.evaluate('document.documentElement.scrollWidth')
 (HERE/'source-menu-de-320-diagnostic.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');p.screenshot(path=str(OUT/'source-menu-de-320-diagnostic.png'));b.close();print(json.dumps(data,ensure_ascii=False))
