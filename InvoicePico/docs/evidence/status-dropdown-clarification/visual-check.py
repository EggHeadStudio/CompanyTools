import json
from pathlib import Path
from playwright.sync_api import sync_playwright
out=Path('InvoicePico/docs/evidence/status-dropdown-clarification');read="async()=>(await import('./src/db.js')).readWorkspace(localStorage.getItem('invoicepico_active'))";rows=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(headless=True)
 for width in [390,1440]:
  for theme in ['light','dark']:
   c=b.new_context(viewport={'width':width,'height':1000},has_touch=width==390,is_mobile=width==390,reduced_motion='reduce');p=c.new_page();errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.goto('http://127.0.0.1:8766/InvoicePico/',wait_until='networkidle');p.locator('[data-interface-language]').select_option('fi')
   p.evaluate("""async theme=>{const f=await import('./tests/invoice_payment_status_fixture.mjs'),db=await import('./src/db.js'),w=f.paymentStatusFixture('entrepreneur','paid','EUR','visual-'+theme);w.settings.appearance=theme;await db.writeWorkspace(w);localStorage.setItem('invoicepico_active',w.id);location.hash='#/app/doc/invoice'}""",theme);p.reload(wait_until='networkidle');s=p.locator('[data-invoice-status-select]');s.wait_for();before=p.evaluate(read)
   assert s.input_value()=='sent' and s.locator('option').evaluate_all('es=>es.map(e=>e.value)')==['draft','sent','cancelled'] and s.locator('option:disabled').count()==0
   badge=p.locator('[data-invoice-effective-status] [data-effective-status-key=Paid]');assert badge.count()==1 and badge.evaluate('e=>getComputedStyle(e).color')=='rgb(18, 107, 79)'
   assert p.locator('.invoice-payment-card .editor-card-head [data-effective-status-key=Paid]').count()==1 and p.locator('.invoice-payment-card .editor-card-head p').count()==0
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
   assert s.evaluate('e=>{const a=e.getBoundingClientRect(),b=e.closest(".editor-card").getBoundingClientRect();return a.left>=b.left&&a.right<=b.right}')
   # Existing financial guard rejects cancellation with recorded payments.
   s.select_option('cancelled');assert s.input_value()=='sent' and badge.is_visible() and p.evaluate(read)==before
   p.locator('.toast').wait_for(state='hidden');p.screenshot(path=str(out/f'selector-{theme}-{width}.png'));assert not errors;rows.append({'width':width,'theme':theme,'manualChoicesOnly':True,'oneEffectiveHeaderBadge':True,'greenPaid':True,'duplicateSubtitleRemoved':True,'paidCancellationRejected':True,'recordsUnchanged':True,'pageErrors':errors});c.close()
 b.close()
(out/'visual-browser.json').write_text(json.dumps(rows,indent=2),encoding='utf-8');print('PASS four light/dark desktop/touch selector checks')
