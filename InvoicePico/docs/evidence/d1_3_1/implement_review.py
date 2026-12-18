"""Apply explicit reviewed values, never infer linguistic fixes from patterns."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent
APP=HERE.parents[2]
review_path=HERE/'translation-review.json'
review=json.loads(review_path.read_text(encoding='utf-8'))
assert review['reviewedRecords']==2342 and len(review['entries'])==2342
entry=next(e for e in review['entries'] if e['id']=='0007:en')
entry['previousDecision']={k:entry[k] for k in ['linguisticDecision','proposedReplacement','reason']}
entry.update(proposedReplacement='Customers',linguisticDecision='CORRECTED',status='CORRECTED',reason='Cross-context consistency review: Clients names the same saved customer entity as Customer, Add customer and Customer details; retain the stable Clients source key.',terminologyReferences=['financial-documents/customer'])
review_path.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
catalog={locale:{} for locale in review['locales']}
for entry in review['entries']:
 assert entry['status']!='PENDING'
 if entry['proposedReplacement'] is not None:catalog[entry['locale']][entry['key']]=entry['proposedReplacement']
new=json.loads((HERE/'new-messages.json').read_text(encoding='utf-8'))
for key,values in new.items():
 assert len(values)==23
 for locale,value in values.items():catalog.setdefault(locale,{})[key]=value
(APP/'src/i18n-d1-3-1.js').write_text('/* Explicit contextual EN/FI catalog corrections. Stable source keys retained.\n * Reviewed decisions: docs/evidence/d1_3_1/translation-review.json.\n * Two complete parameterized messages are supplied in every supported locale.\n * No runtime text cleanup, guessing or automatic semantic approval. */\nexport const D1_3_1_TRANSLATIONS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
p=APP/'src/i18n.js';s=p.read_text(encoding='utf-8');s="import {D1_3_1_TRANSLATIONS} from './i18n-d1-3-1.js';\n"+s
needle='const REVERSE=Object.fromEntries('
assert s.count(needle)==1
s=s.replace(needle,'for(const [locale,entries] of Object.entries(D1_3_1_TRANSLATIONS))Object.assign(COMMON[locale],entries);\n'+needle);p.write_text(s,encoding='utf-8')
p=APP/'src/app.js';s=p.read_text(encoding='utf-8')
before='<p>Paid invoices · last seven months · ${h(ws.org.currency)}</p>'
after='<p data-i18n-key="Recorded payments · last seven months · {currency}" data-i18n-param-currency="${h(ws.org.currency)}">${h(t(\'Recorded payments · last seven months · {currency}\',interfaceLanguage,{currency:ws.org.currency}))}</p>'
assert s.count(before)==1;s=s.replace(before,after)
before='<p>Currently exploring the <strong>${h(t(PLANS[ws.plan].label,interfaceLanguage))}</strong> demo level. No trial, purchase price, payment, renewal or subscription is available. Switching below changes local demo features only.</p>'
key=next(iter(new))
after='<p data-i18n-key="'+key+'" data-i18n-param-plan="${h(t(PLANS[ws.plan].label,interfaceLanguage))}" data-i18n-param-plan-key="${h(PLANS[ws.plan].label)}">${h(t('+json.dumps(key)+',interfaceLanguage,{plan:t(PLANS[ws.plan].label,interfaceLanguage)}))}</p>'
assert s.count(before)==1;s=s.replace(before,after);p.write_text(s,encoding='utf-8')
p=APP/'sw.js';s=p.read_text(encoding='utf-8');assert 'v0.9.42' in s;s=s.replace('v0.9.42','v0.9.43').replace("const SHELL = [","const SHELL = ['./src/i18n-d1-3-1.js',");p.write_text(s,encoding='utf-8')
p=APP/'src/app-config.js';s=p.read_text(encoding='utf-8');assert '0.9.42' in s;s=s.replace('0.9.42','0.9.43');p.write_text(s,encoding='utf-8')
p=APP/'package.json';s=p.read_text(encoding='utf-8');s=s.replace('node --check src/workspace-ux.js','node --check src/i18n-d1-3-1.js && node --check ../scripts/audit-localization-quality.mjs && node --check src/workspace-ux.js');p.write_text(s,encoding='utf-8')
print('Applied explicit catalog values', {locale:len(values) for locale,values in catalog.items()})
