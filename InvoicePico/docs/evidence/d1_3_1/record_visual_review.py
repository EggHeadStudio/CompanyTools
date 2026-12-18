"""Record actual image inspections after the browser evidence has finished writing."""
import hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
names=[
 'final-paid-fi-dark-documents-390.png',
 'final-paid-fi-dark-invoice-1440.png',
 'final-paid-en-light-documents-1440.png',
 'linguistic-fi-app-settings-390.png',
 'pdf/fi-invoice-classic.png',
 'pdf/fi-credit-classic.png',
 'pdf/fi-quote-modern.png',
 'pdf/en-receipt-compact.png',
 'pdf/fi-payslip-compact.png',
 'pdf/en-payslip-modern.png',
 'pdf/fi-reminder-fixed.png',
 'final-demo-cards-fi-768.png',
 'final-storage-cards-fi-375.png',
 'source-menu-de-320-diagnostic.png',
 'final-demo-entry-fi.png',
 'linguistic-fi-app-more-390.png',
 'linguistic-fi-invoice-payment-390.png',
 'linguistic-fi-app-backups-390.png',
 'linguistic-fi-recurring-template-390.png',
 'switch-restore-review-fi-390.png',
]
files=['final/focused/'+name for name in names]
assert all((HERE/name).is_file() for name in files)
result={
 'reviewKind':'AI_VISUAL_INSPECTION',
 'viewedFiles':files,
 'sha256':{name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in files},
 'unresolvedConfirmedDefects':[],
 'findings':[
  'Paid is labelled correctly and green in Finnish dark mobile Documents and desktop editor, and English light desktop Documents. The editable lifecycle remains separate.',
  'Reviewed mobile Settings labels fit their controls; isolated synthetic business names remain user content.',
  'Five document types and the reminder have readable complete A4 output, corrected document labels and no observed heading overlap. English receipts intentionally retain user-authored Finnish terms.',
  'Payroll labels distinguish employer and employee and use the pay-period range; the template remains manual, without statutory certification.',
  'Finnish public demo captions and responsible-computing cards wrap within their sections.',
  'Finnish demo entry separates the named tier and workspace descriptor with a middle dot; mobile More, backup export and payment dialog use clear labels and separate invoice/transaction references.',
  'Edge at 320px keeps the German linked-invoice caption and its identifier inside the button; diagnostic document width is 320px.',
  'Recurring creation uses the read-only Invoice / Not specified source caption. Example dates intentionally use the workspace formatting locale independently of Interface Language. The browser-owned file chooser is not application-authored interface copy; its native caption follows the browser environment.',
 ],
 'limits':'AI-assisted screenshot inspection, not physical iOS/Android, native browser chrome, assistive-technology or independent professional approval. Viewport screenshots may show only the currently scrolled part of a longer screen; complete PDF bounds are checked separately.',
}
(HERE/'final/visual-review.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Recorded',len(files),'actually viewed screenshots')
