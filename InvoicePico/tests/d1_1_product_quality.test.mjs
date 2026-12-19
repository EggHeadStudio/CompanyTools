import {reviewedExpectation} from './reviewed_translation_expectations.mjs';
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {t,LANGUAGES,TRANSLATION_SOURCE_KEYS,TRANSLATION_KEY_COUNTS} from '../src/i18n.js';

const repairs=JSON.parse(readFileSync(new URL('../docs/evidence/d1_1/catalog-repairs.json',import.meta.url)));
test('D.1.1 explicit catalog repairs preserve source identity, format and placeholders',()=>{
 assert.equal(LANGUAGES.length,23);
 assert.equal(TRANSLATION_SOURCE_KEYS.length,1179);
 for(const {code} of LANGUAGES)assert.equal(TRANSLATION_KEY_COUNTS[code],1179,code);
 for(const [locale,entries] of Object.entries(repairs))for(const [key,expected] of Object.entries(entries)){
  assert.equal(t(key,locale),reviewedExpectation(key,locale,expected),`${locale}: ${key}`);
  assert.equal(t(key,'en'),reviewedExpectation(key,'en',key));
  assert.deepEqual([...expected.matchAll(/\{(\w+)\}/g)].map(m=>m[1]),[...key.matchAll(/\{(\w+)\}/g)].map(m=>m[1]));
 }
});
test('D.1.1 pilot distinguishes quotations, employee identifiers and backup passwords',()=>{
 assert.equal(t('New quote','sv'),'Ny offert');
 assert.equal(t('Employee / staff ID','fi'),'Työntekijän tunnus');
 assert.equal(t('Backup passphrase','fi'),'Varmuuskopion salasana');
 assert.equal(t('Company / business name','et'),'Ettevõtte nimi');
 assert.equal(t('{count} saved contacts','fi',{count:2}),'Tallennettuja yhteystietoja: 2');
 assert.equal(t('{count} catalog entries','et',{count:2}),'Tooteid ja teenuseid: 2');
});
test('D.1.1 unavailable-document explanation is complete and interpolated in all 23 locales',()=>{
 const key='{document} requires the {plan} demo plan.';
 for(const {code} of LANGUAGES){
  const value=t(key,code,{document:'DOCUMENT',plan:'PLAN'});
  assert.ok(value.includes('DOCUMENT')&&value.includes('PLAN'),code);
  assert.ok(!value.includes('{'),code);
  if(code!=='en')assert.notEqual(value,'DOCUMENT requires the PLAN demo plan.',code);
 }
});
