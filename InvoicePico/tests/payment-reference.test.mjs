import {test} from 'node:test';
import assert from 'node:assert/strict';
import {
 generateFinnishReference,generateEstonianReference,generateRFReference,
 validateFinnishReference,validateEstonianReference,validateRFReference,
 validatePaymentReference,formatPaymentReference,normalizePaymentReference
} from '../src/payment-reference.js';
import {
 allocateUniquePaymentReference,createWorkspace,makeDocument,sanitizeImportedWorkspace,
 paymentReferenceSchemesForProfile,PLANS,calculateDocument
} from '../src/model.js';
import {encryptBackup,decryptBackup} from '../src/backup.js';
import {B2_1_KEYS,B2_1_TRANSLATIONS} from '../src/i18n-b2-1.js';

test('Finnish official vector, normalization, grouping, and round trip',()=>{
 assert.equal(generateFinnishReference('123456'),'1234561');
 assert.deepEqual(validateFinnishReference('1234561'),{valid:true,code:'valid',canonical:'1234561',formatted:'12 34561'});
 assert.equal(validateFinnishReference('12 34561').canonical,'1234561');
 assert.equal(formatPaymentReference('fiDomestic','1234561'),'12 34561');
});

test('Finnish length, leading-zero, character, and check-digit rules',()=>{
 assert.throws(()=>generateFinnishReference('12'),{code:'invalid-length'});
 assert.throws(()=>generateFinnishReference('12345678901234567890'),{code:'invalid-length'});
 assert.throws(()=>generateFinnishReference('0123'),{code:'leading-zero'});
 assert.throws(()=>generateFinnishReference('12A4'),{code:'invalid-character'});
 assert.equal(validateFinnishReference('123').code,'invalid-length');
 assert.equal(validateFinnishReference('01231').code,'leading-zero');
 assert.equal(validateFinnishReference('12345A').code,'invalid-character');
 assert.equal(validateFinnishReference('1234562').code,'invalid-check-digit');
 assert.equal(generateFinnishReference('1'.repeat(19)).length,20);
 assert.equal(validateFinnishReference('1'.repeat(21)).code,'invalid-length');
});

test('Estonian official calculator vector and independent 7-3-1 check',()=>{
 assert.equal(generateEstonianReference('12131295'),'121312952');
 assert.equal(validateEstonianReference('121312952').valid,true);
 assert.equal(validateEstonianReference('1 2131 2952').canonical,'121312952');
 assert.equal(formatPaymentReference('eeDomestic','121312952'),'1 2131 2952');
 assert.throws(()=>generateEstonianReference(''),{code:'invalid-character'});
 assert.throws(()=>generateEstonianReference('1'.repeat(20)),{code:'invalid-length'});
 assert.throws(()=>generateEstonianReference('12-3'),{code:'invalid-character'});
 assert.equal(validateEstonianReference('12').code,'invalid-check-digit');
 assert.equal(validateEstonianReference('123456789012345678901').code,'invalid-length');
 assert.equal(generateEstonianReference('7').length,2);
 assert.equal(generateEstonianReference('9'.repeat(19)).length,20);
});

test('ISO 11649 official vectors validate independently',()=>{
 assert.equal(generateRFReference('2348236'),'RF332348236');
 assert.equal(validateRFReference('RF332348236').valid,true);
 assert.equal(validateRFReference('RF98 REF 1234').valid,true);
 assert.equal(generateRFReference('REF1234'),'RF98REF1234');
 assert.equal(formatPaymentReference('iso11649','RF332348236'),'RF33 2348 236');
 assert.equal(normalizePaymentReference('iso11649','rf33 2348 236'),'RF332348236');
});

test('ISO 11649 uses exact Mod 97 arithmetic for maximum length',()=>{
 const body='Z9'.repeat(10)+'A',reference=generateRFReference(body);
 assert.equal(reference.length,25);
 assert.equal(validateRFReference(reference).valid,true);
 const rearranged=`${body}RF00`.replace(/[A-Z]/gu,char=>String(char.charCodeAt(0)-55));
 const check=String(98n-(BigInt(rearranged)%97n)).padStart(2,'0');
 assert.equal(reference,`RF${check}${body}`);
});

test('ISO 11649 rejects malformed, overlong, and incorrect references',()=>{
 assert.equal(validateRFReference(generateRFReference('a1b2')).valid,true);
 assert.throws(()=>generateRFReference(''),{code:'invalid-character'});
 assert.throws(()=>generateRFReference('A'.repeat(22)),{code:'invalid-length'});
 assert.throws(()=>generateRFReference('AB-12'),{code:'invalid-character'});
 assert.throws(()=>generateRFReference('ß'),{code:'invalid-character'});
 assert.equal(validateRFReference('RF1AAB12').code,'invalid-format');
 assert.equal(validateRFReference('RF00AB12').code,'invalid-check-digit');
 assert.equal(validateRFReference(`RF00${'A'.repeat(22)}`).code,'invalid-format');
 assert.equal(validateRFReference('RF00ÄBC').code,'invalid-format');
 assert.equal(validateRFReference('RF00ßA').code,'invalid-format');
});

test('workspace allocator advances, skips collisions, and persists stable sequences',()=>{
 const ws=createWorkspace('Reference Ltd','simple');
 const first=makeDocument(ws,'invoice'),second=makeDocument(ws,'invoice');
 ws.documents.push(first,second);
 const a=allocateUniquePaymentReference(ws,first,'fiDomestic');
 assert.equal(a.value,generateFinnishReference(a.base));
 ws.paymentReferenceSequence=a.sequence;
 first.paymentReference={scheme:'fiDomestic',value:a.value};
 const b=allocateUniquePaymentReference(ws,second,'fiDomestic');
 assert.ok(b.sequence>a.sequence);assert.notEqual(b.value,a.value);
 ws.paymentReferenceSequence=b.sequence;
 assert.equal(allocateUniquePaymentReference(ws,second,'fiDomestic').sequence,b.sequence+1);
 assert.throws(()=>allocateUniquePaymentReference(ws,second,'unstructured'),{code:'unsupported-scheme'});
});

test('profile matrix exposes only supported reference schemes across all plans',()=>{
 assert.deepEqual(paymentReferenceSchemesForProfile('FI'),['none','fiDomestic','iso11649','unstructured']);
 assert.deepEqual(paymentReferenceSchemesForProfile('EE'),['none','eeDomestic','iso11649','unstructured']);
 for(const profile of ['DE','NL','SE','OTHER'])assert.deepEqual(paymentReferenceSchemesForProfile(profile),['none','unstructured','iso11649']);
 for(const plan of Object.keys(PLANS)){const ws=createWorkspace(`${plan} workspace`,plan),doc=makeDocument(ws,'invoice');assert.equal(doc.paymentReference.scheme,'none');assert.equal(calculateDocument(doc).total,0)}
});

test('import migration preserves reference values and freezes historical issued records',()=>{
 const ws=createWorkspace('Legacy Ltd','advanced'),issued=makeDocument(ws,'invoice'),draft=makeDocument(ws,'invoice');
 issued.status='sent';issued.paymentReference={scheme:'fiDomestic',value:'12 34561'};draft.paymentReference={scheme:'unstructured',value:'MANUAL REF'};ws.documents=[issued,draft];
 const clean=sanitizeImportedWorkspace(ws);
 assert.equal(clean.documents[0].paymentReference.value,'1234561');assert.equal(clean.documents[0].paymentReferenceFrozen,true);
 assert.equal(clean.documents[1].paymentReference.value,'MANUAL REF');assert.equal(clean.documents[1].paymentReferenceFrozen,false);
 assert.ok(Number.isSafeInteger(clean.paymentReferenceSequence));
});

test('encrypted backup round trip preserves scheme, value, sequence, and issued lock',async()=>{
 const ws=createWorkspace('Backup Ltd','entrepreneur'),doc=makeDocument(ws,'invoice');doc.paymentReference={scheme:'iso11649',value:'rf33 2348 236'};doc.paymentReferenceFrozen=true;ws.documents=[doc];ws.paymentReferenceSequence=1000000001;
 const envelope=await encryptBackup(ws,'safe test passphrase'),restored=await decryptBackup(envelope,'safe test passphrase');
 assert.deepEqual(restored.documents[0].paymentReference,{scheme:'iso11649',value:'RF332348236',unsupportedScheme:''});
 assert.equal(restored.documents[0].paymentReferenceFrozen,true);assert.equal(restored.paymentReferenceSequence,1000000001);
});

test('new interface strings exist for all supported locales with no missing values',()=>{
 assert.equal(B2_1_KEYS.length,20);assert.equal(Object.keys(B2_1_TRANSLATIONS).length,23);
 const placeholders=text=>[...text.matchAll(/\{([\w]+)\}/gu)].map(match=>match[1]).sort().join(',');
 for(const [locale,entries] of Object.entries(B2_1_TRANSLATIONS)){assert.equal(Object.keys(entries).length,B2_1_KEYS.length,locale);for(const key of B2_1_KEYS){assert.ok(entries[key]?.trim(),`${locale}: ${key}`);assert.equal(placeholders(entries[key]),placeholders(key),`${locale}: placeholder drift in ${key}`)}}
});

test('unstructured references remain explicitly unverified',()=>{
 assert.equal(validatePaymentReference('unstructured','Ref 123').code,'unstructured');
 assert.equal(validatePaymentReference('unstructured','').code,'empty');
});
