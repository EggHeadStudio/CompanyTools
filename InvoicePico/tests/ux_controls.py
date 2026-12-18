"""User-operable access to controls now inside native D.1.2 disclosures.

No force clicks, DOM visibility changes, ignored errors or weakened assertions.
Only closed ancestor <details> elements are opened via their visible summaries.
"""
def reveal_control(control):
 if not control.count():control.wait_for(state='attached')
 if control.is_visible():return control
 # Element handles keep ancestor identity stable while opening changes :open.
 for section in control.locator('xpath=ancestor::details').element_handles():
  if control.is_visible():break
  if not section.evaluate('e=>e.open'):section.query_selector(':scope > summary').click()
 return control

def wait_for_control(page,selector,**options):
 """Retain visible-wait assertions after following any native disclosure."""
 control=page.locator(selector)
 control.wait_for(state='attached',timeout=options.get('timeout',30000))
 reveal_control(control).wait_for(**options)
 return control.element_handle()
