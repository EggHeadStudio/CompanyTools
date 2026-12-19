"""Additional bounded-viewport pictures: keep fixed action/navigation bars outside the inspected card."""
import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'tests'));OUT=HERE/'final/visual-extra';OUT.mkdir(parents=True,exist_ok=True)
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import install,lang,go
from ux_controls import reveal_control
with sync_playwright() as p:
 b=p.chromium.launch(headless=True);c=b.new_context(viewport={'width':390,'height':1000},reduced_motion='reduce');page=c.new_page();install(page);lang(page,'fi');go(page,'/app/settings','#settings-form');reveal_control(page.locator('[name="paymentProfileCountry"]')).select_option('SE');reveal_control(page.locator('[name="bankgiro"]')).fill('1234567');reveal_control(page.locator('[name="swedishOcrMode"]')).select_option('ocr4');reveal_control(page.locator('[name="swedishOcrLengths"]')).fill('12, 14')
 rows=[]
 for locale,theme,section in [('fi','light','swedish-agreement'),('sv','light','reference-help'),('fi','dark','swedish-agreement')]:
  lang(page,locale)
  if page.locator('.app-shell').get_attribute('data-theme')!=theme:page.locator('[data-action="toggle-theme"]').click()
  card=page.locator(f'[data-ux-section="{section}"]');reveal_control(card.locator(':scope > summary'))
  if not card.evaluate('e=>e.open'):card.locator(':scope > summary').click()
  r=card.bounding_box();page.mouse.wheel(0,r['y']-160);page.wait_for_timeout(150);r=card.bounding_box()
  bars=page.locator('#settings-form > .form-footer,.mobile-nav').evaluate_all('es=>es.filter(e=>e.getClientRects().length).map(e=>e.getBoundingClientRect().toJSON())')
  assert 0<=r['y'] and r['y']+r['height']<=1000,(section,r)
  assert not any(min(r['y']+r['height'],bar['bottom'])>max(r['y'],bar['top']) and min(r['x']+r['width'],bar['right'])>max(r['x'],bar['left']) for bar in bars),(r,bars)
  name=f'{locale}-{theme}-{section}-390.png';card.screenshot(path=str(OUT/name));rows.append({'file':name,'card':r,'fixedBars':bars,'actualViewport':[390,1000],'noActionBarIntersection':True})
 (OUT/'geometry.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');c.close();b.close();print('PASS clean actual 390px/1000px card captures without action-bar intersections')
