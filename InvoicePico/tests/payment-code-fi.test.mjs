import test from 'node:test';
import assert from 'node:assert/strict';
import {encodeFinnishVirtualBarcode,decodeFinnishVirtualBarcode,encodeFinnishCode128C,validateFinnishPaymentCodeConsistency,validateFinnishPaymentCodeInputs} from '../src/payment-code-fi.js';
import {generateRFReference} from '../src/payment-reference.js';
import {B3_1_KEYS} from '../src/i18n-b3-1.js';
import {LANGUAGES,hasTranslation} from '../src/i18n.js';

const official=[
 {version:4,iban:'FI79 4405 2020 0360 82',amount:'4883.15',reference:'868516259619897',dueDate:'2010-06-12',payload:'479440520200360820048831500000000868516259619897100612',check:40},
 {version:4,iban:'FI58 1017 1000 0001 22',amount:'482.99',reference:'559582243294671',dueDate:'2012-01-31',payload:'458101710000001220004829900000000559582243294671120131',check:55},
 {version:4,iban:'FI02 5000 4640 0013 02',amount:'693.80',reference:'69875672083435364',dueDate:'2011-07-24',payload:'402500046400013020006938000000069875672083435364110724',check:14},
 {version:4,iban:'FI15 6601 0001 5306 41',amount:'7444.54',reference:'7758474790647489',dueDate:'2019-12-19',payload:'415660100015306410074445400000007758474790647489191219',check:63},
 {version:4,iban:'FI16 8000 1400 0502 67',amount:'935.85',reference:'78777679656628687',dueDate:'',payload:'416800014000502670009358500000078777679656628687000000',check:30},
 {version:4,iban:'FI73 3131 3001 0000 58',amount:'0.00',reference:'868624',dueDate:'2013-08-09',payload:'473313130010000580000000000000000000000000868624130809',check:68},
 {version:4,iban:'FI83 3301 0001 1007 75',amount:'150000.20',reference:'92125374252539897737',dueDate:'2016-05-25',payload:'483330100011007751500002000092125374252539897737160525',check:45},
 {version:4,iban:'FI39 3636 3002 0924 92',amount:'1.03',reference:'590738390',dueDate:'2023-03-11',payload:'439363630020924920000010300000000000000590738390230311',check:9},
 {version:4,iban:'FI92 3939 0001 0033 91',amount:'0.02',reference:'1357914',dueDate:'2099-12-24',payload:'492393900010033910000000200000000000000001357914991224',check:30},
 {version:5,iban:'FI79 4405 2020 0360 82',amount:'4883.15',reference:'RF09868516259619897',dueDate:'2010-06-12',payload:'579440520200360820048831509000000868516259619897100612',check:74},
 {version:5,iban:'FI58 1017 1000 0001 22',amount:'482.99',reference:'RF06559582243294671',dueDate:'2010-01-31',payload:'558101710000001220004829906000000559582243294671100131',check:31},
 // The current Finance Finland guide's invoice 3 row contains only 52 data digits
 // while declaring 54 and lists a checksum that does not match that row. This is
 // the standards-correct 54-digit value for its printed invoice details.
 {version:5,iban:'FI02 5000 4640 0013 02',amount:'693.80',reference:'RF61698756720839',dueDate:'2011-07-24',payload:'502500046400013020006938061000000000698756720839110724',check:34},
 {version:5,iban:'FI15 6601 0001 5306 41',amount:'7444.54',reference:'RF847758474790647489',dueDate:'2019-12-19',payload:'515660100015306410074445484000007758474790647489191219',check:16},
 {version:5,iban:'FI16 8000 1400 0502 67',amount:'935.85',reference:'RF6078777679656628687',dueDate:'',payload:'516800014000502670009358560000078777679656628687000000',check:15},
 {version:5,iban:'FI73 3131 3001 0000 58',amount:'0.00',reference:'RF10868624',dueDate:'2013-08-09',payload:'573313130010000580000000010000000000000000868624130809',check:91},
 {version:5,iban:'FI83 3301 0001 1007 75',amount:'150000.20',reference:'RF7192125374252539897737',dueDate:'2016-05-25',payload:'583330100011007751500002071092125374252539897737160525',check:80},
 {version:5,iban:'FI39 3636 3002 0924 92',amount:'1.03',reference:'RF66590738390',dueDate:'2023-03-11',payload:'539363630020924920000010366000000000000590738390230311',check:10},
 {version:5,iban:'FI92 3939 0001 0033 91',amount:'0.02',reference:'RF951357914',dueDate:'2099-12-24',payload:'592393900010033910000000295000000000000001357914991224',check:33}
];

function inputOf(row){return {paymentProfile:'FI',iban:row.iban,amount:row.amount,currency:'EUR',dueDate:row.dueDate,paymentReference:{scheme:row.version===4?'fiDomestic':'iso11649',value:row.reference}}}

test('Finance Finland v5.3 official v4 and v5 test invoices produce the exact 54 digits and Code 128 checksum',()=>{
 for(const row of official){
  const input=inputOf(row),encoded=encodeFinnishVirtualBarcode(input),decoded=decodeFinnishVirtualBarcode(encoded.payload),symbol=encodeFinnishCode128C(encoded.payload);
  assert.equal(encoded.payload.length,54);assert.match(encoded.payload,/^\d{54}$/u);assert.equal(encoded.payload,row.payload);
  assert.equal(decoded.version,row.version);assert.equal(decoded.ibanNumericPart,row.iban.replace(/^FI/u,'').replace(/\s/gu,''));assert.equal(decoded.amountCents,BigInt(Math.round(Number(row.amount)*100)));assert.equal(decoded.reference,row.reference);assert.equal(decoded.dueDate,row.dueDate?row.dueDate.slice(2,4)+row.dueDate.slice(5,7)+row.dueDate.slice(8,10):'000000');
  assert.deepEqual(symbol.codewords.slice(0,1),[105]);assert.deepEqual(symbol.codewords.slice(1,28),Array.from({length:27},(_,i)=>Number(row.payload.slice(i*2,i*2+2))));assert.equal(symbol.checkDigit,row.check);assert.equal(symbol.codewords.at(-1),106);assert.equal(symbol.patterns[0],'211232');assert.equal(symbol.patterns.at(-1),'2331112');assert.equal(symbol.moduleCount,332);
  assert.equal(validateFinnishPaymentCodeConsistency(input).valid,true);
 }
});

test('Finnish payment barcode rejects incompatible or invalid payment data without altering references',()=>{
 const valid=inputOf(official[1]);
 for(const change of [
  {iban:'DE89370400440532013000'},
  {iban:'FI00 1017 1000 0001 22'},
  {iban:'FI00 0000 0000 0000 00'},
  {currency:'SEK'},
  {paymentProfile:'DE'},
  {paymentReference:{scheme:'fiDomestic',value:'559582243294670'}},
  {paymentReference:{scheme:'unstructured',value:'memo'}},
  {dueDate:'2027-02-29'},
  {amount:'1000000.00'},
  {amount:'1.001'},
 ])assert.equal(validateFinnishPaymentCodeInputs({...valid,...change}).valid,false);
 const letters={...valid,paymentReference:{scheme:'iso11649',value:generateRFReference('AB123')}};
 assert.equal(validateFinnishPaymentCodeInputs(letters).code,'rf-not-numeric');
 assert.equal(valid.paymentReference.value,'559582243294671');
 assert.throws(()=>decodeFinnishVirtualBarcode('123'),/54 digits/u);
});

test('zero due date is encoded only when no date is supplied and valid dates are timezone independent',()=>{
 const noDate={...inputOf(official[1]),dueDate:''};assert.equal(encodeFinnishVirtualBarcode(noDate).decoded.dueDate,'000000');
 const date={...inputOf(official[1]),dueDate:'2099-12-24'};assert.equal(encodeFinnishVirtualBarcode(date).decoded.dueDate,'991224');
});

test('numeric RF references up to the full 23-digit barcode field remain representable',()=>{
 const reference=generateRFReference('123456789012345678901'),input={...inputOf(official[1]),paymentReference:{scheme:'iso11649',value:reference}};
 assert.equal(reference.length,25);
 const encoded=encodeFinnishVirtualBarcode(input);
 assert.equal(encoded.payload.length,54);
 assert.equal(encoded.decoded.reference,reference);
});

test('all Finnish payment-code interface and accessibility strings are translated in all 23 locales',()=>{
 for(const {code} of LANGUAGES)for(const key of B3_1_KEYS)assert.ok(hasTranslation(key,code),`${code} is missing: ${key}`);
});
