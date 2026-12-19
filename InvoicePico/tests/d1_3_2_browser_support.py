"""D.1.3.2 uses the existing real-workspace browser helpers and geometry gate."""
import os
from pathlib import Path
from d1_3_1_browser_support import WIDTHS,READ,BASE,lang,go,install,expand,geometry as base_geometry
OUT=Path(os.environ.get('INVOICEPICO_D132_OUTPUT',Path(__file__).resolve().parents[1]/'docs/evidence/d1_3_2/preliminary'))
OUT.mkdir(parents=True,exist_ok=True)
SWITCHES=['en','et','sv','et','en','et','sv','fi','sv']

def geometry(page):
 # Match the established global-matrix contract: settle fonts and viewport
 # reflow before applying the unchanged one-pixel control/overflow assertions.
 page.evaluate('()=>document.fonts.ready');page.wait_for_timeout(120)
 try:base_geometry(page)
 except AssertionError:
  diagnostic=page.evaluate("""()=>({url:location.href,locale:document.documentElement.lang,width:innerWidth,scrollWidth:document.documentElement.scrollWidth,modal:document.querySelector('#modal-root')?.innerText,offenders:[...document.querySelectorAll('body *')].filter(e=>e.getClientRects().length&&e.getBoundingClientRect().right>innerWidth+1).slice(-12).map(e=>({tag:e.tagName,cls:e.className,text:e.textContent.slice(0,100),rect:e.getBoundingClientRect().toJSON()}))})""")
  print('GEOMETRY FAILURE',diagnostic,flush=True);page.screenshot(path=str(OUT/'geometry-failure.png'));raise
