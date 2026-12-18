"""Readable browser crops and practical contrast/scaling observations, no image edits."""
import json, os, re
from pathlib import Path
from ux_controls import reveal_control
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1];OUT=Path(os.environ.get('INVOICEPICO_ACCEPTANCE_OUTPUT',str(ROOT/'docs/evidence/d1_1')))
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
observations=[]
with sync_playwright() as p:
 browser=p.chromium.launch(headless=True);context=browser.new_context(viewport={'width':1440,'height':900},reduced_motion='reduce');page=context.new_page();page.goto(BASE,wait_until='networkidle');reveal_control(page.locator('[data-interface-language]')).select_option('en');page.evaluate("location.hash='#/signin'");reveal_control(page.locator('[data-action="open-demo"][data-plan="entrepreneur"]')).click();page.wait_for_url('**/#/app/dashboard');page.evaluate("async()=>{const f=await import('./tests/c2_fixture.mjs'),d=await import('./src/db.js'),w=f.c2Fixture();await d.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id)}");page.reload(wait_until='networkidle')
 for language,width,route,selector in [('en',1440,'/','.hero'),('fi',390,'/app/backups','.backup-grid section'),('et',768,'/app/documents','main'),('sv',390,'/app/more','.more-grid'),('de',1024,'/app/doc/draft','#preview-panel'),('el',320,'/app/clients','main'),('uk',768,'/app/recurring','.recurring-template-card')]:
  page.evaluate('(r)=>location.hash="#"+r',route);page.set_viewport_size({'width':width,'height':900});reveal_control(page.locator('[data-interface-language]').first).select_option(language);page.evaluate('()=>document.fonts.ready');page.wait_for_timeout(180)
  target=page.locator(selector).first
  if not target.count():target=page.locator('main').first
  file='review-'+language+'-'+str(width)+'.png';target.screenshot(path=str(OUT/file));observations.append({'locale':language,'width':width,'route':route,'screenshot':file,'scrollWidth':page.evaluate('document.documentElement.scrollWidth')});assert observations[-1]['scrollWidth']<=width+1
 page.evaluate("location.hash='#/app/more'");page.set_viewport_size({'width':390,'height':844});reveal_control(page.locator('[data-interface-language]')).select_option('fi');page.wait_for_timeout(120)
 for theme in ['light','dark']:
  current=page.locator('.app-shell').get_attribute('data-theme')
  if current!=theme:reveal_control(page.locator('[data-action="toggle-theme"]')).click()
  page.wait_for_function('(theme)=>document.querySelector(".app-shell")?.dataset.theme===theme',arg=theme)
  page.wait_for_timeout(200);page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
  page.screenshot(path=str(OUT/('review-mobile-more-'+theme+'.png')))
  colors=page.locator('.app-topbar .btn-primary').evaluate('(e)=>({foreground:getComputedStyle(e).color,background:getComputedStyle(e).backgroundImage,solidBackground:getComputedStyle(e).backgroundColor})')
  def lum(rgb):
   c=[int(n)/255 for n in re.findall(r'\d+',rgb)[:3]];c=[n/12.92 if n<=.04045 else ((n+.055)/1.055)**2.4 for n in c];return sum(a*b for a,b in zip(c,[.2126,.7152,.0722]))
  stops=re.findall(r'rgb\([^)]+\)',colors['background']) or [colors['solidBackground']];ratios=[round((max(lum(colors['foreground']),lum(s))+.05)/(min(lum(colors['foreground']),lum(s))+.05),2) for s in stops]
  assert min(ratios)>=4.5,(theme,colors,ratios)
  colors['mobileLinkForeground']=page.locator('.more-grid a').first.evaluate('(e)=>getComputedStyle(e).color')
  colors['mobileLinkBackground']=page.locator('.more-grid .panel').first.evaluate('(e)=>getComputedStyle(e).backgroundColor')
  colors['moreGroupContrasts']=[]
  for panel in page.locator('.more-grid .panel').all():
   foreground=panel.locator('a').first.evaluate('e=>getComputedStyle(e).color');background=panel.evaluate('e=>getComputedStyle(e).backgroundColor')
   ratio=round((max(lum(foreground),lum(background))+.05)/(min(lum(foreground),lum(background))+.05),2);assert ratio>=4.5,(theme,foreground,background,ratio);colors['moreGroupContrasts'].append(ratio)
  colors['mobileLinkContrast']=round((max(lum(colors['mobileLinkForeground']),lum(colors['mobileLinkBackground']))+.05)/(min(lum(colors['mobileLinkForeground']),lum(colors['mobileLinkBackground']))+.05),2)
  assert colors['mobileLinkContrast']>=4.5,(theme,colors)
  observations.append({'theme':theme,'defaultPrimaryButton':colors,'contrastAtGradientStops':ratios,'scope':'Default colors only; user-selected colors and whole-site certification not implied'})
 # Equivalent 2x output scale / reduced CSS viewport. This is CDP emulation,
 # not a physical display or native browser-UI zoom certification.
 cdp=context.new_cdp_session(page);cdp.send('Emulation.setDeviceMetricsOverride',{'width':720,'height':500,'deviceScaleFactor':2,'mobile':False});page.wait_for_timeout(180)
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1');page.screenshot(path=str(OUT/'review-scale-2x.png'))
 observations.append({'cssViewport':720,'deviceScaleFactor':2,'physicalPixels':1440,'reflowNoHorizontalOverflow':True,'nativeBrowserUiZoom':'NOT TESTED'})
 browser.close()
(OUT/'visual-observations.json').write_text(json.dumps(observations,ensure_ascii=False,indent=2),encoding='utf-8');print('PASS visual crops, default contrast observations and 2x scale emulation')
