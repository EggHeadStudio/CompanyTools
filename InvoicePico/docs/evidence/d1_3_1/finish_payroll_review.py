"""Apply the final three visually confirmed payroll PDF presentation fixes."""
import json
from pathlib import Path
HERE=Path(__file__).resolve().parent;APP=HERE.parents[2]
p=APP/'src/pdf.js';s=p.read_text(encoding='utf-8');patches={"label(doc,'FROM')":"label(doc,doc.kind==='payslip'?'EMPLOYER':'FROM')","label(doc,'BILL TO')":"label(doc,doc.kind==='payslip'?'EMPLOYEE':'BILL TO')","${label(doc,'Period start')}: ${date(doc.payPeriodStart)} ? ${date(doc.payPeriodEnd)}":"${label(doc,'Pay period')}: ${date(doc.payPeriodStart)} – ${date(doc.payPeriodEnd)}"}
for before,after in patches.items():assert s.count(before)==1,before;s=s.replace(before,after)
p.write_text(s,encoding='utf-8');p=HERE/'pdf-presentation-replacements.json';prior=json.loads(p.read_text(encoding='utf-8'));assert len(prior)==3;prior.update(patches);p.write_text(json.dumps(prior,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
d=json.loads((HERE/'translation-review.json').read_text(encoding='utf-8'));catalog={locale:{} for locale in d['locales']}
for e in d['entries']:
 if e['proposedReplacement'] is not None:catalog[e['locale']][e['key']]=e['proposedReplacement']
for key,values in json.loads((HERE/'new-messages.json').read_text(encoding='utf-8')).items():
 assert len(values)==23
 for locale,value in values.items():catalog.setdefault(locale,{})[key]=value
(APP/'src/i18n-d1-3-1.js').write_text('/* Explicit contextual EN/FI catalog corrections; stable original keys retained.\n * Review: docs/evidence/d1_3_1/translation-review.json.\n * Two complete messages and two payroll headings are supplied in all 23 locales.\n * No runtime cleanup, guessing or automatic semantic approval. */\nexport const D1_3_1_TRANSLATIONS = '+json.dumps(catalog,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
for name in ['c3_core_integration.test.mjs','d1_1_product_quality.test.mjs','browser_c4_update.py','d1_3_1_localization_quality.test.mjs','verify_d1_3_1_acceptance.py']:
 p=APP/'tests'/name;s=p.read_text(encoding='utf-8');assert '1173' in s;s=s.replace('1173','1175').replace('2346','2350')
 if name=='d1_3_1_localization_quality.test.mjs':s=s.replace('three documented label/heading','six documented label/heading').replace('Object.keys(replacements).length,3','Object.keys(replacements).length,6').replace("assert.ok(keys.includes('Applied credit'));","keys.push('EMPLOYER','EMPLOYEE','Pay period');assert.ok(keys.includes('Applied credit'));")
 if name=='verify_d1_3_1_acceptance.py':s=s.replace("'ADDED_REVIEWED':2","'ADDED_REVIEWED':4").replace("'exactReminderPdfPresentationFixes':3","'exactPdfPresentationFixes':6")
 p.write_text(s,encoding='utf-8')
print('Applied payroll role/date-label bindings and dash; final catalog:',len(catalog['en']),'EN pack values, 1175 merged keys expected')
