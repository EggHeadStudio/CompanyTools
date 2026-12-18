import os
from pathlib import Path
from ux_controls import reveal_control
ROOT=Path(__file__).resolve().parents[1]
OUT=Path(os.environ.get('INVOICEPICO_D131_OUTPUT',ROOT/'docs/evidence/d1_3_1/final/focused'));OUT.mkdir(parents=True,exist_ok=True)
BASE=os.environ.get('INVOICEPICO_TEST_URL','http://127.0.0.1:8766/InvoicePico/')
READ="async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))"
WIDTHS=[320,375,390,430,768,1024,1440,1920]
def lang(page,locale):reveal_control(page.locator('[data-interface-language]').first).select_option(locale)
def go(page,route,selector='main#page-content h1'):
 page.evaluate('r=>location.hash="#"+r',route);page.wait_for_selector(selector);page.wait_for_timeout(90)
def install(page,tier='entrepreneur'):
 page.goto(BASE,wait_until='networkidle');page.wait_for_selector('[data-interface-language]')
 page.evaluate("""async tier=>{const f=await import('./tests/c2_fixture.mjs'),db=await import('./src/db.js'),w=f.c2Fixture(tier);await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/dashboard'}""",tier)
 page.reload(wait_until='networkidle');page.wait_for_selector('.stat-grid')
def expand(page):
 for section in page.locator('details[data-ux-section]').all():
  if not section.evaluate('e=>e.open'):reveal_control(section.locator(':scope > summary')).click()
def geometry(page):
 page.evaluate('()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r)))')
 assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 bad=page.evaluate("""()=>[...document.querySelectorAll('input:not([type=hidden]),select,textarea,button')].filter(e=>e.getClientRects().length&&getComputedStyle(e).visibility!=='hidden'&&!e.closest('[data-document-content]')).filter(e=>{const r=e.getBoundingClientRect();return r.left< -1||r.right>innerWidth+1}).map(e=>({tag:e.tagName,text:e.textContent?.slice(0,70),name:e.name,rect:e.getBoundingClientRect().toJSON(),viewport:innerWidth,parent:e.parentElement.outerHTML.slice(0,500)}))""")
 assert not bad,bad
