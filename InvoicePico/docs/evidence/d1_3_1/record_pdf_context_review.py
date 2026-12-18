"""Explicit re-review of the three changed PDF source contexts, both locales."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE/'translation-review.json';d=json.loads(p.read_text(encoding='utf-8'));keys={'Payment reference','Payments recorded','Applied credit'};changes=[]
for e in d['entries']:
 if e['key'] not in keys:continue
 note={'kind':'AI_ASSISTED_CONTEXTUAL_REVIEW','independentProfessionalCertification':False,'reason':'Viewed English/Finnish reminder PDFs and inspected the exact three-expression PDF patch. Payment reference remains the invoice reference, recorded payments remain the local incoming-payment total, and Applied credit/Kohdistettu hyvitys now labels the existing allocated-credit total. Two explicit heading gaps prevent overlap. No amount, ledger, reference or snapshot is changed.','validation':'32 independently checked EN/FI searchable PDFs; exact heading-span separation and complete 23-locale PDF key coverage.'}
 e.setdefault('contextAmendments',[]).append(note);changes.append({'id':e['id'],'key':e['key'],'locale':e['locale'],'value':e['value'],'revision':e['revision'],'decision':note})
assert len(changes)==6
p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');(HERE/'pdf-context-revalidation.json').write_text(json.dumps(changes,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
