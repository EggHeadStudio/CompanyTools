"""Capture the confirmed small-screen credit modal issue before its scoped fix."""
import json,sys
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import OUT,install,go,lang
from ux_controls import reveal_control
with sync_playwright() as pw:
 phase='after' if '--after' in sys.argv else 'before'
 b=pw.chromium.launch(headless=True);p=b.new_page(viewport={'width':320,'height':1000},reduced_motion='reduce');install(p);lang(p,'fi');go(p,'/app/doc/invoice-issued','.editor-form');reveal_control(p.locator('[data-action="create-credit-note"]')).click();p.wait_for_selector('[data-form="create-credit-note"]');p.screenshot(path=str(OUT/(phase+'-credit-modal-320.png')))
 data=p.locator('[data-form="create-credit-note"]').evaluate("e=>({rect:e.getBoundingClientRect().toJSON(),children:[...e.querySelectorAll('input,span,textarea,button')].map(n=>({tag:n.tagName,name:n.name,text:n.textContent.slice(0,100),rect:n.getBoundingClientRect().toJSON(),minWidth:getComputedStyle(n).minWidth,display:getComputedStyle(n).display}))})")
 (OUT/(phase+'-credit-modal-320.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');b.close()
