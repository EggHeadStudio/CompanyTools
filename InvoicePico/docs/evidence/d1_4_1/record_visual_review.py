"""Record only the ten final images actually opened with view_image in this turn."""
import json,hashlib
from pathlib import Path
E=Path(__file__).resolve().parent
observations={
 'final/visual-extra/fi-light-swedish-agreement-390.png':'Finnish native agreement controls and all ownership/eligibility explanations are readable inside the card; actual viewport scrolling avoids fixed action bars.',
 'final/visual-extra/sv-light-reference-help-390.png':'Swedish complete reference explanation distinguishes four identities; full text fits the card and the viewport without truncation.',
 'final/visual-extra/fi-dark-swedish-agreement-390.png':'Dark theme has readable agreement labels, mode/length inputs and warnings; no fixed-action overlap in this actual viewport capture.',
 'final/product-ux/fi-signin-390.png':'Finnish public demo entry: shared capabilities, real tier differences, no purchase/account claim, contained creation/language controls.',
 'final/product-ux/sv-signin-390.png':'Swedish public entry controls and descriptions remain contained. Full-page capture includes surplus lower background; no critical control is clipped.',
 'final/product-ux/billing-entrepreneur-1440.png':'Desktop three-card comparison lists common capabilities in Simple and actual Advanced/Entrepreneur additions; inactive commerce disclosures remain.',
 'final/product-ux/ordinary-invoice.png':'Actual blank-workspace A4 export: issuer/customer, 100 +25.50 tax =125.50, ordinary bank details and current software attribution are readable.',
 'final/product-ux/payment-fi.png':'FI reference, barcode and virtual representation are contained on one A4 page with totals/terms, no overlap. Saved German document language and Finnish user terms remain independent.',
 'final/product-ux/payment-se.png':'Swedish Bankgirot OCR reference, destination and SEK amount are readable; no inappropriate Finnish barcode is emitted.',
 'final/product-ux/synthetic-brand.png':'German software footer uses ExampleProduct while InvoicePico user-owned business text and document number remain unchanged.'
}
rows=[]
for name,note in observations.items():
 file=E/name;assert file.is_file();rows.append({'file':name,'sha256':hashlib.sha256(file.read_bytes()).hexdigest(),'actuallyOpenedWithViewImage':True,'observation':note})
out={'actuallyViewed':True,'reviewer':'AI-assisted direct visual inspection using view_image; not physical-device or professional certification','files':rows,'additionalChecks':'Original 1000px-height geometry/scroll tests remain. Additional 390×1000 card captures explicitly check no fixed-action-bar intersection. No screenshot was edited. Early tall element screenshots show normal fixed-bar capture overlays and are not substituted for the bounded card inspection.','physicalDevices':'NOT TESTED'}
(E/'final/visual-review.json').write_text(json.dumps(out,ensure_ascii=False,indent=2),encoding='utf-8');print('Recorded ten actually viewed final images and exact hashes')
