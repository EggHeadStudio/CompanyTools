"""Publish the completed explicit review and its unresolved approval scope."""
import csv,io,json,collections
from pathlib import Path
HERE=Path(__file__).resolve().parent;DOCS=HERE.parents[1]
p=HERE/'translation-review.json';review=json.loads(p.read_text(encoding='utf-8'))
for e in review['entries']:
 n=int(e['id'].split(':')[0]);e['ownershipClassification']='application-owned-demo-example' if 1002<=n<=1007 else 'intentionally-preserved-technical-identifier' if e['key']=='N/A' else 'application-owned-interface-or-document-label'
 if e['key']=='Chile':e['ownershipClassification']='legitimate-proper-country-name'
 e['excludedOwnership']='User-entered values and protected canonical legal contract bodies are not catalog values and are not rewritten.'
p.write_text(json.dumps(review,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
for locale in ['en','fi']:
 checkpoint={**review,'locales':[locale],'entries':[e for e in review['entries'] if e['locale']==locale]}
 (HERE/('review-checkpoint-'+locale+'.json')).write_text(json.dumps(checkpoint,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
register=[]
for e in review['entries']:
 if not e['specialistReviewRequired']:continue
 register.append({'id':e['id'],'key':e['key'],'locale':e['locale'],'currentTextAtBaseline':e['oldTranslation'],'proposedCorrection':e['proposedReplacement'],'implementedText':e['newTranslation'],'context':e['contexts'],'legalOrProfessionalAmbiguity':e['specialistReason'],'requiredReviewer':'Qualified privacy/commercial legal reviewer and, where payment/tax/document meaning is involved, an accountant or bank-scheme specialist.','requiredDecision':'Approve the wording in the actual target-market and product context, or provide an exact replacement. Engineering linguistic acceptance is not this approval.','reviewStatus':'PENDING_INDEPENDENT_SPECIALIST_APPROVAL','engineeringLinguisticDecision':e['linguisticDecision']})
(HERE/'legal-wording-register.json').write_text(json.dumps({'entries':register,'count':len(register),'canonicalLegalBodiesChanged':False},ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
buffer=io.StringIO();writer=csv.DictWriter(buffer,fieldnames=['id','locale','key','oldText','proposedText','implementedText','context','ambiguity','requiredReviewer','status']);writer.writeheader()
for r in register:writer.writerow({'id':r['id'],'locale':r['locale'],'key':r['key'],'oldText':r['currentTextAtBaseline'],'proposedText':r['proposedCorrection'],'implementedText':r['implementedText'],'context':json.dumps(r['context'],ensure_ascii=False),'ambiguity':r['legalOrProfessionalAmbiguity'],'requiredReviewer':r['requiredReviewer'],'status':r['reviewStatus']})
(HERE/'legal-wording-register.csv').write_text(buffer.getvalue(),encoding='utf-8-sig')
summary='''# D.1.3.1 legal and professional wording register

**PENDING independent specialist approval.** This is an engineering linguistic review, not legal, accounting, tax or bank certification. Canonical legal contract bodies remain unchanged.

The complete dedicated table is [CSV](evidence/d1_3_1/legal-wording-register.csv); structured contexts and exact old/proposed/implemented wording are in [JSON](evidence/d1_3_1/legal-wording-register.json). It contains **732 locale records (366 concepts × English/Finnish)**. A grammatical correction can be implemented while its jurisdictional interpretation still requires external approval. Unchanged sensitive wording is included too.

| Scope | Representative correction / preserved limitation | Required reviewer / decision | Status |
|---|---|---|---|
| Consumer rights | “Nosto & peruutus” → “Peruuttaminen ja irtisanominen” | Consumer/commercial counsel; distinguish withdrawal and termination | PENDING |
| Privacy roles | Processor/controller → henkilötietojen käsittelijä/rekisterinpitäjä | Privacy counsel; confirm actual processing roles | PENDING |
| Source legal drafts | Canonical English remains the source; UI language does not replace it | Qualified counsel; approve contracts and any authoritative translations | PENDING |
| Demo acknowledgement | Local tutustumismerkintä, not consent, contract acceptance or purchase | Privacy/commercial counsel | PENDING |
| Issuing | Vahvistaminen in explanatory UI; Sent/Lähetetty caption retained | Accountant/legal reviewer; jurisdictional issuance meaning | PENDING |
| Payments and credits | Maksukirjauksen kumoaminen does not move/refund bank funds | Accountant; bank-settlement statements | PENDING |
| Payment references | Finnish/Estonian/RF and Bankgirot OCR remain separate | Bank-scheme specialist; actual bank agreement and acceptance | PENDING |
| Bank barcode / SEPA QR | Existing encoders unchanged; no bank certification claimed | Bank/payment specialist | PENDING |
| Regulatory fields | Manual evidence remains unverified; layout is not clearance | Target-country legal/tax specialist | PENDING |
| Payroll/reminders | Manual payroll template and fee-free reminder limits remain | Payroll/accounting/consumer-law specialist | PENDING |
| Storage and encrypted backup | Browser-confirmed saves and authenticated files are not external guarantees | Security/privacy reviewer; user disclosures | PENDING |
| Public demo claims | No production trial, purchase, payment, renewal or subscription | Owner plus commercial counsel; D.1 gate remains blocked | PENDING |

No seller identity, business registration, support contact, production integration or market approval has been invented. The [glossary](INVOICEPICO_TERMINOLOGY_GLOSSARY.md) cites terminology references without declaring product compliance.
'''
(DOCS/'D_1_3_1_LEGAL_WORDING_REGISTER.md').write_text(summary,encoding='utf-8')
changed=[e for e in review['entries'] if e['linguisticDecision']=='CORRECTED'];added=[e for e in review['entries'] if e['linguisticDecision']=='ADDED_REVIEWED']
lines=['# D.1.3.1 translation changelog','','AI-assisted contextual review, 18 December 2026. Stable original keys retained.','','| Locale | Baseline reviewed | Unchanged accepted | Corrected | New reviewed | Final reviewed |','|---|---:|---:|---:|---:|---:|']
for locale in ['en','fi']:
 c=review['counts'][locale];lines.append(f"| {locale} | 1,171 | {c['REVIEWED_UNCHANGED']} | {c['CORRECTED']} | {c['ADDED_REVIEWED']} | {sum(c.values()):,} |")
lines+=['','**463 existing values corrected; eight EN/FI new-source reviews; 2,350 total final decisions.** All other 21 locales retain every original value and receive only the same four new sources (two complete messages and two payroll headings). This is not semantic acceptance of those dictionaries.','','Full old/new/context/reason/terminology/provenance: [translation-review.json](evidence/d1_3_1/translation-review.json). Twelve directly read review batches plus the cross-context amendments are retained beside it. Specialist approval: [dedicated register](D_1_3_1_LEGAL_WORDING_REGISTER.md).','','## Why four new sources were necessary','','- Billing previously assembled an English prefix, translated plan name and suffix. One complete `{plan}` paragraph fixes Finnish inflection and preserves the exact inactive-demo limitation. All 23 locales supplied. Old fragment keys remain stable.','- The chart previously embedded the selected currency in a raw English sentence whose catalog key ended in EUR. One complete `{currency}` caption follows the real recorded-payment metric, translates immediately and works with non-EUR workspaces. All 23 locales supplied. No calculation changed.','','## Exact corrections','','| Record | Locale | Source key | Old text | Reviewed replacement | Reason |','|---|---|---|---|---|---|']
index=lines.index('## Exact corrections');lines[index:index]=['- Payroll PDFs need an employer role and a pay-period range. New EMPLOYER and Pay period labels avoid reusing invoice-seller and period-start captions for different concepts. The existing EMPLOYEE source is reused. All 23 locales supplied; the literal question-mark separator is replaced by an en dash. No stored period/date or payroll calculation changes.','']
def cell(value):return str(value or '').replace('|','&#124;').replace('\n','<br>')
for e in changed:lines.append('| '+' | '.join(cell(v) for v in [e['id'],e['locale'],e['key'],e['oldTranslation'],e['newTranslation'],e['reason']])+' |')
(DOCS/'D_1_3_1_TRANSLATION_CHANGELOG.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
print('Published changelog and complete specialist register:',len(changed),'corrections;',len(register),'specialist records')
