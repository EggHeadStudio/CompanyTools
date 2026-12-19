"""Persist explicit decisions after direct reading; never infer semantic approval."""
import json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;p=HERE/'translation-review.json'
review=json.loads((p if p.exists() else HERE/'baseline-inventory.json').read_text(encoding='utf-8'));bp=HERE/sys.argv[1];batch=json.loads(bp.read_text(encoding='utf-8'));start,end=batch['range']
entries=[e for e in review['entries'] if start<=int(e['id'].split(':')[0])<=end]
assert len(entries)==(end-start+1)*2 and all(e['status']=='PENDING' for e in entries)
assert set(batch['corrections'])<=set(e['id'] for e in entries)
for e in entries:
 fix=batch['corrections'].get(e['id']);specialist=int(e['id'].split(':')[0]) in batch.get('specialistKeys',[])
 e.update(oldTranslation=e['value'],newTranslation=fix[0] if fix else e['value'],currentTranslation=e['value'],proposedReplacement=fix[0] if fix else None,linguisticDecision='CORRECTED' if fix else 'REVIEWED_UNCHANGED',status='REQUIRES_SPECIALIST_REVIEW' if specialist else 'CORRECTED' if fix else 'REVIEWED_UNCHANGED',reason=fix[1] if fix else 'Directly reviewed both actual values against their recorded UI/document roles. '+batch['summary'],confidence='high',specialistReviewRequired=specialist,specialistReason=batch.get('specialistReason') if specialist else None,terminologyReferences=[fix[2]] if fix else ['D_1_3_2_ET_SV_TERMINOLOGY_GLOSSARY.md'],reviewer={'kind':'AI_ASSISTED_CONTEXTUAL_REVIEW','independentProfessionalCertification':False,'batch':bp.name,'method':batch['method']})
review['reviewedRecords']=sum(e['status']!='PENDING' for e in review['entries']);review['reviewKind']='Direct AI-assisted contextual ET/SV review, not independent native/legal/accounting/bank approval'
p.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Recorded',start,end,review['reviewedRecords'],'/',len(review['entries']))
