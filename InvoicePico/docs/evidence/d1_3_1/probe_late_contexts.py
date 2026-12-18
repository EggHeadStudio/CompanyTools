"""Capture the real ownership/binding defects before correcting their source."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2];sys.path.insert(0,str(APP/'tests'))
from playwright.sync_api import sync_playwright
from d1_3_1_browser_support import install,go,lang,READ,OUT
from ux_controls import reveal_control
rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True);p=b.new_page(viewport={'width':1440,'height':1000},reduced_motion='reduce');install(p)
 for doc,target in [('credit','invoice-issued'),('converted','quote')]:
  lang(p,'en');go(p,'/app/doc/'+doc,'.editor-form');link=reveal_control(p.locator('a[href="#/app/doc/'+target+'"].btn').first);before=link.inner_text();original=p.evaluate(READ);lang(p,'fi');after=link.inner_text();assert p.evaluate(READ)==original;rows.append({'document':doc,'href':link.get_attribute('href'),'english':before,'afterFinnishSwitch':after,'skippedAsUserData':link.get_attribute('data-no-i18n') is not None});p.screenshot(path=str(OUT/('before-'+doc+'-source-link.png')))
 go(p,'/app/settings','#settings-form');chip=p.locator('.settings-side .chip');rows.append({'settingsPlanBadge':chip.inner_text() if chip.count() else p.locator('.chip').all_inner_texts(),'locale':'fi'})
 b.close()
(HERE/'before-context-bindings.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
