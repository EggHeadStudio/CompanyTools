"""Record an explicitly completed AI review batch; never infer review from a scan."""
import json,sys
from pathlib import Path
root=Path(__file__).resolve().parent
inventory=json.loads((root/'baseline/inventory.json').read_text(encoding='utf-8'))
path=root/'translation-review.json'
review=json.loads(path.read_text(encoding='utf-8')) if path.exists() else inventory
batch_path=root/sys.argv[1];batch=json.loads(batch_path.read_text(encoding='utf-8'));start,end=batch['range']
selected=[entry for entry in review['entries'] if start<=int(entry['id'].split(':')[0])<=end]
assert len(selected)==(end-start+1)*2 and all(entry['status']=='PENDING' for entry in selected)
assert set(batch['corrections'])<=set(entry['id'] for entry in selected)
for entry in selected:
 correction=batch['corrections'].get(entry['id']);specialist=int(entry['id'].split(':')[0]) in batch.get('specialistKeys',[])
 entry.update(currentTranslation=entry['value'],proposedReplacement=correction[0] if correction else None,linguisticDecision='CORRECTED' if correction else 'REVIEWED_UNCHANGED',status='REQUIRES_SPECIALIST_REVIEW' if specialist else 'CORRECTED' if correction else 'REVIEWED_UNCHANGED',reason=correction[1] if correction else 'Reviewed in the recorded source/module and document/UI context; meaning, grammar and action role retained. '+batch['summary'],confidence='medium' if specialist else 'high',specialistReviewRequired=specialist,specialistReason=batch.get('specialistReason') if specialist else None,terminologyReferences=[correction[2]] if correction else ['LOCALIZATION_STYLE_GUIDE.md'],reviewer={'kind':'AI_ASSISTED_CONTEXTUAL_REVIEW','independentProfessionalCertification':False,'batch':batch_path.name,'method':batch['method']})
review['reviewedRecords']=sum(entry['status']!='PENDING' for entry in review['entries'])
path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print('Recorded',start,end,'reviewed',review['reviewedRecords'],'/',len(review['entries']))
