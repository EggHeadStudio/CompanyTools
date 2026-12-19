"""Explicit final cross-context decisions, recorded after reading all 2,350 values."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE/'translation-review.json';d=json.loads(p.read_text(encoding='utf-8'))
fixes={
 '0151:et':('Kliendi viide / ostutellimus','Align the abbreviated PO control with the full Customer reference / purchase order label; both identify the customer, not the bank payment reference.'),
 '0485:et':('Allkirja seaded on saadaval dokumendiredaktoris.','Use Seaded consistently for settings across signature and workspace interfaces.'),
 '0601:et':('Lähtesta makseseaded','Use Seaded consistently for the payment-settings reset action.'),
 '0603:et':('Makseseaded lähtestati. Bankgiro number ja arveandmed säilitati.','Use the same payment-settings noun as its reset action.'),
 '1109:sv':('Utfärdandedatum','The common document-details control serves quotes, receipts and credit notes as well as invoices. Use generic issue date, consistent with validation, rather than restricting it to invoice date.')
}
for e in d['entries']:
 if e['id'] not in fixes:continue
 value,reason=fixes[e['id']];e.setdefault('contextualAmendments',[]).append({'previousProposal':e['newTranslation'],'newProposal':value,'reason':reason})
 e.update(newTranslation=value,proposedReplacement=value,linguisticDecision='CORRECTED',reason=reason)
 if not e['specialistReviewRequired']:e['status']='CORRECTED'
 e['reviewer']['finalCrossContextRead']=True
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
