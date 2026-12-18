"""Bind the explicit decisions to the current catalog revision, retaining originals."""
import json,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent
p=HERE/'translation-review.json';review=json.loads(p.read_text(encoding='utf-8'))
current=json.loads((HERE/'current-inventory.json').read_text(encoding='utf-8'))
old={(e['key'],e['locale']):e for e in review['entries']}
result=[]
for entry in current['entries']:
 prior=old.get((entry['key'],entry['locale']))
 if prior:
  assert prior['status']!='PENDING'
  expected=prior['proposedReplacement'] if prior['proposedReplacement'] is not None else prior.get('oldTranslation',prior['value'])
  assert entry['value']==expected,(entry['id'],entry['value'],expected)
  original=prior.get('oldTranslation',prior['value']);prior_context=prior.get('originalContexts',prior['contexts'])
  updated={**prior,**{k:entry[k] for k in ['contexts','revision','findings','value','category']},'oldTranslation':original,'newTranslation':entry['value'],'currentTranslation':entry['value'],'originalContexts':prior_context,'contextReview':'Existing UI/PDF roles retained. Explicit complete-message bindings reviewed for billing and the currency chart. Final catalog module ownership and source locations recorded; no automatic approval of newly discovered keys.'}
 else:
  new_keys=list(json.loads((HERE/'new-messages.json').read_text(encoding='utf-8')))
  assert entry['key'] in new_keys
  stable_ids={new_keys[0]:1172,'Recorded payments · last seven months · {currency}':1173,'EMPLOYER':1174,'Pay period':1175}
  entry={**entry,'inventoryOrdinalId':entry['id'],'id':str(stable_ids[entry['key']])+':'+entry['locale']}
  updated={**entry,'oldTranslation':None,'newTranslation':entry['value'],'currentTranslation':entry['value'],'status':'REQUIRES_SPECIALIST_REVIEW','linguisticDecision':'ADDED_REVIEWED','proposedReplacement':entry['value'],'reason':'Explicit AI semantic review of complete parameterized billing paragraph or recorded-payment/currency chart caption. Full message avoids English word-order fragments and never derives currency from UI language. New values supplied in all 23 locales.','confidence':'high','specialistReviewRequired':True,'specialistReason':'Public demo disclaimers and accounting presentation retain engineering meaning; independent legal/accounting approval remains pending.','terminologyReferences':['style/complete-messages','payments/cash-chart','commercial/demo-tiers'],'reviewer':{'kind':'AI_ASSISTED_CONTEXTUAL_REVIEW','independentProfessionalCertification':False,'batch':'new-messages.json','method':'Directly authored and read EN/FI messages, independently checking action, parameters and existing demo/cash metric meaning; no automatic semantic approval.'}}
 if entry['key'] in ['EMPLOYER','Pay period']:
  updated.update(status='ADDED_REVIEWED',linguisticDecision='ADDED_REVIEWED',reason='Explicit AI contextual review of the payroll PDF: use the employer role and pay-period concept rather than invoice-seller terminology or a range labelled only Period start. These are document labels, not new payroll functionality. Supplied in every supported locale.',confidence='high',specialistReviewRequired=False,specialistReason=None,terminologyReferences=['financial-documents/payroll-roles','financial-documents/pay-period'],reviewer={'kind':'AI_ASSISTED_CONTEXTUAL_REVIEW','independentProfessionalCertification':False,'batch':'new-messages.json / payroll PDF visual review','method':'Directly authored and read EN/FI labels, inspected real payroll output and checked the existing manual-template roles and date range.'})
 result.append(updated)
current.update(entries=result,reviewedRecords=len(result),baselineSourceKeys=1171,reviewKind='AI-assisted contextual linguistic engineering review; not independent native-speaker/legal/accounting certification',counts={locale:dict(collections.Counter(e['linguisticDecision'] for e in result if e['locale']==locale)) for locale in ['en','fi']})
p.write_text(json.dumps(current,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for locale in ['en','fi']:
 checkpoint={**current,'locales':[locale],'entries':[e for e in result if e['locale']==locale]}
 (HERE/('review-checkpoint-'+locale+'.json')).write_text(json.dumps(checkpoint,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(current['counts']);print('Specialist records',sum(e['specialistReviewRequired'] for e in result))
