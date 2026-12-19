import {PAYMENT_EXPLANATIONS} from '../src/i18n-d1-4-1.js';
const D141_KEYS=new Set(Object.values(PAYMENT_EXPLANATIONS));
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {t,LANGUAGES,TRANSLATION_SOURCE_KEYS,TRANSLATION_KEY_COUNTS,hasTranslation} from '../src/i18n.js';
import {D1_3_2_TRANSLATIONS} from '../src/i18n-d1-3-2.js';
import {placeholders} from '../../CompanyToolsCore/src/v1/i18n.js';
import {qualityFindings,statusFindings,reviewRevision,reconcileReview} from '../../scripts/audit-localization-quality.mjs';
const read=n=>JSON.parse(readFileSync(new URL('../docs/evidence/d1_3_2/'+n,import.meta.url)));
const review=read('translation-review.json'),baseline=read('baseline/all-locale-values.json');
test('D.1.3.2 every ET/SV value has an explicit final-context linguistic decision',()=>{
 assert.equal(review.reviewedRecords,2350);assert.equal(review.entries.length,2350);
 for(const locale of ['et','sv']){
  const rows=review.entries.filter(e=>e.locale===locale);assert.equal(rows.length,1175);assert.deepEqual(new Set(rows.map(e=>e.key)),new Set(TRANSLATION_SOURCE_KEYS.filter(k=>!D141_KEYS.has(k))));
  for(const e of rows){assert.notEqual(e.status,'PENDING');assert.ok(e.reason&&e.contexts&&e.confidence&&e.terminologyReferences.length);assert.equal(e.reviewer.kind,'AI_ASSISTED_CONTEXTUAL_REVIEW');assert.equal(e.reviewer.independentProfessionalCertification,false);assert.equal(e.revision,reviewRevision(e));assert.equal(e.oldTranslation,baseline[locale][e.key]);assert.equal(t(e.key,locale),e.newTranslation);assert.equal(e.value,e.newTranslation);assert.deepEqual(placeholders(e.newTranslation),placeholders(e.key));assert.ok(['REVIEWED_UNCHANGED','CORRECTED'].includes(e.linguisticDecision));if(e.specialistReviewRequired){assert.equal(e.status,'REQUIRES_SPECIALIST_REVIEW');assert.ok(e.specialistReason)}}
 }
});
test('D.1.3.2 static pack contains exactly the explicit corrections and no new source keys',()=>{
 const changes=read('translation-changes.json');assert.equal(changes.newSourceKeys,0);assert.equal(changes.entries.length,861);
 for(const locale of ['et','sv']){
  const rows=review.entries.filter(e=>e.locale===locale&&e.linguisticDecision==='CORRECTED');assert.equal(rows.length,locale==='et'?429:432);assert.deepEqual(D1_3_2_TRANSLATIONS[locale],Object.fromEntries(rows.map(e=>[e.key,e.newTranslation])));
 }
 assert.equal(TRANSLATION_SOURCE_KEYS.length,1179);
});
test('D.1.3.2 independent business, banking, grammar, privacy and document expectations',()=>{
 const expected={
  Invoice:['Arve','Faktura'],Quote:['Pakkumine','Offert'],'Credit note':['Kreeditarve','Kreditfaktura'],Receipt:['Kviitung','Kvitto'],'Payroll statement':['Palgaleht','Lönebesked'],
  Paid:['Makstud','Betald'],Overdue:['Üle tähtaja','Förfallen'],Cancelled:['Tühistatud','Makulerad'],Draft:['Mustand','Utkast'],Sent:['Saadetud','Skickad'],
  'Reverse payment':['Tühista maksekirje','Återför betalningspost'],'Outstanding balance':['Tasumata jääk','Utestående belopp'],
  'Original invoice reference':['Algse arve number','Ursprungsfakturans nummer'],
  'Revenue overview':['Registreeritud maksete ülevaade','Översikt över registrerade betalningar'],
  'Withdrawal & cancellation':['Taganemisõigus ja tellimuse lõpetamine','Ångerrätt och uppsägning'],
  'Local-first storage':['Andmed salvestatakse vaikimisi seadmesse','Data lagras lokalt som standard'],
  'Legal':['Õigusteave','Juridisk information'],
  'EMPLOYER':['TÖÖANDJA','ARBETSGIVARE'],'EMPLOYEE':['TÖÖTAJA','ANSTÄLLD'],'Pay period':['Palgaperiood','Löneperiod'],
  'Payment reference':['Makseviide','Betalningsreferens'],'Bankgiro number':['Bankgiro number','Bankgironummer'],
  'Default document language':['Dokumentide vaikekeel','Standardspråk för dokument'],
  'Confirm restore':['Kinnita taastamine','Bekräfta återställning'],
  'Export an encrypted backup':['Ekspordi krüptitud varukoopia','Exportera en krypterad säkerhetskopia'],
  'Payment amount must be greater than zero.':['Maksesumma peab olema suurem kui null.','Betalningsbeloppet måste vara större än noll.']
 };
 for(const [key,pair] of Object.entries(expected))for(const [i,locale] of ['et','sv'].entries())assert.equal(t(key,locale),pair[i],locale+': '+key);
 assert.equal(t('Your PDF is created on-device','et'),'Sinu PDF luuakse seadmes');assert.equal(t('Your Data & Backup Responsibility','et'),'Sinu andmed ja vastutus varundamise eest');
 assert.equal(t('Status','sv'),'Status');
 assert.equal(t('Record this payment of {amount}?','et',{amount:'12,50 €'}),'Kas registreerida makse summas 12,50 €?');
 assert.equal(t('Record this payment of {amount}?','sv',{amount:'12,50 kr'}),'Registrera betalningen på 12,50 kr?');
});
test('D.1.3.2 all 23 catalogs complete; other 21 locales remain bit-for-value unchanged',()=>{
 assert.equal(LANGUAGES.length,23);
 for(const {code} of LANGUAGES){assert.equal(TRANSLATION_KEY_COUNTS[code],1179);for(const key of TRANSLATION_SOURCE_KEYS){assert.ok(hasTranslation(key,code));assert.deepEqual(placeholders(t(key,code)),placeholders(key));if(!D141_KEYS.has(key)&&!['et','sv'].includes(code))assert.equal(t(key,code),baseline[code][key])}}
});
test('D.1.3.2 audit flags confirmed malformed prefixes without approving or modifying them',()=>{
 for(const [locale,values] of [['et',['A. andmed','I on üle vaadanud','One ilus']],['sv',['A endast demo','I har granskat','Record betalning','Nr. molnkonto','Local demo arbetsyta']]])for(const value of values)assert.ok(qualityFindings('Heading',value,locale,'Heading').includes('suspicious-leading-character'));
 for(const [locale,value] of [['et','Arve'],['sv','Arbetsyta']])assert.ok(!qualityFindings('Heading',value,locale,'Heading').includes('suspicious-leading-character'));
 for(const locale of ['et','sv']){const values=Object.fromEntries(review.entries.filter(e=>e.locale===locale).map(e=>[e.key,e.newTranslation]));assert.deepEqual(statusFindings(values,locale),[]);assert.ok(statusFindings({...values,Paid:values.Draft},locale).some(e=>e.type==='known-status-inconsistency'))}
 const e=review.entries[0];assert.notEqual(reconcileReview(e,e).status,'PENDING');assert.equal(reconcileReview({...e,value:e.value+'!'},e).status,'PENDING');assert.equal(reconcileReview({...e,contexts:{...e.contexts,newMeaning:true}},e).status,'PENDING');assert.equal(reconcileReview(e,null).status,'PENDING');
});
test('D.1.3.2 final ET/SV checkpoints and prior EN/FI reconciliations are complete and stable',()=>{
 for(const locale of ['et','sv']){const cp=read('review-checkpoint-'+locale+'.json');assert.equal(cp.entries.length,1175);for(const e of cp.entries){assert.equal(e.locale,locale);assert.notEqual(e.status,'PENDING');assert.notEqual(reconcileReview(e,e).status,'PENDING')}}
 const reconciliation=read('checkpoint-reconciliation.json');assert.equal(reconciliation.result,'PASS');for(const locale of ['en','fi','et','sv']){assert.equal(reconciliation.locales[locale].pending,0);assert.equal(reconciliation.locales[locale].secondReconciliationStable,true)}
});
