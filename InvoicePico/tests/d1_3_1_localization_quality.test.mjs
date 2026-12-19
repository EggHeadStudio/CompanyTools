import {PAYMENT_EXPLANATIONS} from '../src/i18n-d1-4-1.js';
const D141_KEYS=new Set(Object.values(PAYMENT_EXPLANATIONS));
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {t,LANGUAGES,TRANSLATION_SOURCE_KEYS,TRANSLATION_KEY_COUNTS,hasTranslation} from '../src/i18n.js';
import {placeholders} from '../../CompanyToolsCore/src/v1/i18n.js';
import {qualityFindings,statusFindings,reviewRevision,reconcileReview} from '../../scripts/audit-localization-quality.mjs';
import {reviewedExpectation} from './reviewed_translation_expectations.mjs';
const read=name=>JSON.parse(readFileSync(new URL('../docs/evidence/d1_3_1/'+name,import.meta.url)));
const review=read('translation-review.json'),baseline=read('baseline/inventory.json');
test('D.1.3.1 every EN/FI key has an explicit contextual review, including unchanged entries',()=>{
 assert.equal(review.entries.length,2350);assert.equal(review.reviewedRecords,2350);
 for(const locale of ['en','fi']){
  const entries=review.entries.filter(entry=>entry.locale===locale);
  assert.equal(entries.length,1175);assert.equal(new Set(entries.map(entry=>entry.key)).size,1175);
  assert.deepEqual(new Set(entries.map(entry=>entry.key)),new Set(TRANSLATION_SOURCE_KEYS.filter(k=>!D141_KEYS.has(k))));
  for(const entry of entries){assert.notEqual(entry.status,'PENDING');assert.ok(entry.reason&&entry.confidence&&entry.contexts&&entry.terminologyReferences.length);assert.equal(entry.reviewer.kind,'AI_ASSISTED_CONTEXTUAL_REVIEW');assert.equal(entry.reviewer.independentProfessionalCertification,false);assert.equal(t(entry.key,locale),entry.newTranslation);assert.equal(entry.revision,reviewRevision(entry));assert.deepEqual(placeholders(entry.value),placeholders(entry.key));if(entry.specialistReviewRequired)assert.equal(entry.status,'REQUIRES_SPECIALIST_REVIEW')}
 }
});
test('D.1.3.1 independently specified important financial, privacy and grammar corrections',()=>{
 const expected={
  'Clients':['Customers','Asiakkaat'], 'Client':['Customer','Asiakas'],
  'Paid':['Paid','Maksettu'],'Overdue':['Overdue','Myöhässä'],'Draft':['Draft','Luonnos'],'Sent':['Sent','Lähetetty'],'Cancelled':['Cancelled','Peruutettu'],
  'Quote':['Quote','Tarjous'],'Credit note':['Credit note','Hyvityslasku'],
  'EMPLOYER':['EMPLOYER','TYÖNANTAJA'],'EMPLOYEE':['EMPLOYEE','TYÖNTEKIJÄ'],'Pay period':['Pay period','Palkkakausi'],
  'Local-first storage':['Local-first storage','Paikallinen tallennus'],
  'Withdrawal & cancellation':['Withdrawal & cancellation','Peruuttaminen ja irtisanominen'],
  'Legal':['Legal','Oikeudelliset tiedot'],
  'Reverse payment':['Reverse recorded payment','Kumoa maksukirjaus'],
  'Virtual payment code':['Virtual bank barcode','Virtuaaliviivakoodi'],
  'Original invoice reference':['Original invoice number','Alkuperäisen laskun numero'],
  'Revenue overview':['Recorded payments overview','Kirjattujen maksujen yhteenveto'],
  'Record this payment of {amount}?':['Record this payment of {amount}?','Kirjataanko maksu, jonka summa on {amount}?'],
  'Unsupported InvoicePico encrypted backup.':['Unsupported InvoicePico encrypted backup.','Tätä InvoicePicon salattua varmuuskopiota ei tueta.']
 };
 for(const [key,values] of Object.entries(expected))for(const [index,locale] of ['en','fi'].entries())assert.equal(t(key,locale),values[index],locale+': '+key);
});
test('D.1.3.1 all 23 catalogs complete; original other-language values remain unchanged',()=>{
 assert.equal(LANGUAGES.length,23);
 for(const {code} of LANGUAGES){assert.equal(TRANSLATION_KEY_COUNTS[code],1179);for(const key of TRANSLATION_SOURCE_KEYS){assert.ok(hasTranslation(key,code));assert.deepEqual(placeholders(t(key,code)),placeholders(key))}}
 // Capture the original full 23-locale baseline independently of final source.
 const all=read('baseline/all-locale-values.json');
 for(const [locale,entries] of Object.entries(all))if(!['en','fi'].includes(locale))for(const [key,value] of Object.entries(entries))assert.equal(t(key,locale),reviewedExpectation(key,locale,value),locale+': '+key);
 assert.equal(baseline.sourceKeys,1171);
});
test('D.1.3.1 audit detects defects without claiming semantic approval; revisions invalidate changes',()=>{
 assert.ok(qualityFindings('Hi {name}','Hei','fi','Hi {name}').includes('placeholder-mismatch'));
 assert.ok(qualityFindings('Hello','Hello','fi','Hello').includes('copied-english-review'));
 assert.ok(qualityFindings('Header','Iovat tarkistaneet','fi','Header').includes('suspicious-leading-character'));
 assert.ok(qualityFindings('Hi',' Hei\u0001 ','fi','Hi').includes('unexpected-control-character'));
 assert.ok(qualityFindings('Hi','Hei\u200b','fi','Hi').includes('invisible-format-character-review'));
 assert.ok(statusFindings({Paid:'Luonnos',Draft:'Luonnos'},'fi').some(x=>x.type==='known-status-inconsistency'));
 assert.ok(statusFindings({Paid:'Luonnos',Draft:'Luonnos'},'fi').some(x=>x.type==='duplicate-distinct-status'));
 const entry=review.entries[0];assert.notEqual(reconcileReview(entry,entry).status,'PENDING');
 for(const changed of [{...entry,value:entry.value+'!'},{...entry,contexts:{...entry.contexts,changedMeaning:true}},{...entry,key:'New key'}])assert.equal(reconcileReview(changed,entry).status,'PENDING');
 assert.equal(reconcileReview(entry,null).status,'PENDING');
});
test('D.1.3.1 PDF source differs only by six documented label/heading presentation expressions',()=>{
 const baseline=readFileSync(new URL('../docs/evidence/d1_3_1/baseline/pdf-source.js.txt',import.meta.url),'utf8').replaceAll('\r\n','\n');
 let expected=baseline;
 const replacements=read('pdf-presentation-replacements.json');assert.equal(Object.keys(replacements).length,6);
 for(const [before,after] of Object.entries(replacements)){assert.equal(expected.split(before).length-1,1);expected=expected.replace(before,after)}
 assert.equal(readFileSync(new URL('../src/pdf.js',import.meta.url),'utf8').replaceAll('\r\n','\n'),expected);
});
test('D.1.3.1 literal shared document and reminder labels exist in every supported catalog',()=>{
 const source=readFileSync(new URL('../src/pdf.js',import.meta.url),'utf8');
 const keys=[...source.matchAll(/(?:\bline\(|\blabel\(doc,|\bt\()\s*['"]([^'"]+)['"]/gu)].map(match=>match[1]);
 assert.ok(keys.length>40);keys.push('EMPLOYER','EMPLOYEE','Pay period');assert.ok(keys.includes('Applied credit'));assert.ok(!keys.includes('Applied credits'));
 for(const key of keys)for(const {code} of LANGUAGES)assert.ok(hasTranslation(key,code),code+': PDF label '+key);
});
