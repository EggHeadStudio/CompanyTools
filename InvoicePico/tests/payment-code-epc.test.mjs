import {test} from 'node:test';
import assert from 'node:assert/strict';
import {buildEpcPaymentPayload,parseEpcPaymentPayload,validateEpcPaymentData,validateEpcIban,encodeEpcQr,EPC_QR_MAX_BYTES,EPC_QR_MAX_VERSION} from '../src/payment-code-epc.js';
import {generateRFReference} from '../src/payment-reference.js';
import {createWorkspace,makeDocument,DOCUMENT_FIELD_DEFAULTS,effectiveDocumentFieldVisibility,sanitizeImportedWorkspace} from '../src/model.js';
import {encryptBackup,decryptBackup} from '../src/backup.js';

const base={beneficiary:'Muster GmbH',iban:'DE89370400440532013000',currency:'EUR',amount:'12.30'};

test('official EPC069-12 v3.1 version 001 reference fixture is preserved exactly',()=>{
 const fixture=['BCD','001','1','SCT','BHBLDEHHXXX','Franz Mustermänn','DE71110220330123456789','EUR12.3','GDDS','RF18539007547034'].join('\n');
 assert.equal(new TextEncoder().encode(fixture).length,96);
 const fields=fixture.split('\n');assert.deepEqual(fields,['BCD','001','1','SCT','BHBLDEHHXXX','Franz Mustermänn','DE71110220330123456789','EUR12.3','GDDS','RF18539007547034']);
 assert.equal(fixture.endsWith('\n'),false);
});

test('official EPC version 002 fixture has optional empty BIC and unstructured remittance positions',()=>{
 const fixture=['BCD','002','2','SCT','','François D\'Alsace S.A.','FR1420041010050500013M02606','EUR12.3','','','Client:Marie Louise La Lune'].join('\n');
 const parsed=parseEpcPaymentPayload(fixture);assert.equal(parsed.valid,true);assert.equal(parsed.bic,'');assert.equal(parsed.beneficiary,"François D'Alsace S.A.");assert.equal(parsed.unstructuredMessage,'Client:Marie Louise La Lune');assert.equal(parsed.beneficiaryInfo,'');assert.equal(fixture.endsWith('\n'),false);assert.equal([...fixture].length,103);assert.equal(Buffer.from(fixture,'latin1').length,103);
});

test('generated version 002 uses UTF-8 bytes and exact ordered empty intermediate fields',()=>{
 const generated=buildEpcPaymentPayload({...base,beneficiary:'Ångström Oy',unstructuredMessage:'Invoice INV-4'});
 assert.equal(generated.payload,['BCD','002','1','SCT','','Ångström Oy','DE89370400440532013000','EUR12.30','','','Invoice INV-4'].join('\n'));
 assert.equal(generated.byteLength,new TextEncoder().encode(generated.payload).length);
 assert.equal(generated.payload.endsWith('\n'),false);
 assert.equal(generated.fields[4],'');assert.equal(generated.fields[9],'');assert.equal(generated.fields[10],'Invoice INV-4');
});

test('generated RF and unstructured remittance are mutually exclusive and canonical RF is reused',()=>{
 const rf=generateRFReference('INV20260001');
 const structured=buildEpcPaymentPayload({...base,rfReference:rf,paymentReferenceScheme:'iso11649'});
 assert.equal(structured.rfReference,rf);assert.equal(structured.fields[9],rf);assert.equal(structured.fields[10],'');
 assert.equal(validateEpcPaymentData({...base,rfReference:rf,unstructuredMessage:'also this'}).code,'conflicting-remittance');
 assert.equal(validateEpcPaymentData({...base,rfReference:'12345'}).code,'invalid-rf-reference');
 assert.equal(validateEpcPaymentData({...base,paymentReferenceScheme:'fiDomestic'}).code,'domestic-reference-not-encoded');
 assert.equal(validateEpcPaymentData({...base,paymentReferenceScheme:'fiDomestic',unstructuredMessage:'12345'}).valid,true);
});

test('explicit SEPA remittance mode requires a selected message and reports matching caveats',()=>{
 assert.equal(validateEpcPaymentData({...base,remittanceMode:'unstructured'}).code,'message-required');
 assert.equal(validateEpcPaymentData({...base,remittanceMode:'none',unstructuredMessage:'invoice 7'}).code,'message-mode-mismatch');
 const freeText=validateEpcPaymentData({...base,remittanceMode:'unstructured',unstructuredMessage:'invoice 7'});
 assert.equal(freeText.valid,true);assert.equal(freeText.fields[10],'invoice 7');assert.match(freeText.warningKey,/not a structured reference/u);
 const noReference=validateEpcPaymentData({...base,remittanceMode:'none'});
 assert.equal(noReference.valid,true);assert.match(noReference.warningKey,/manual review/u);
 assert.equal(validateEpcPaymentData({...base,iban:'GI75NWBK000000007099453',bic:'NWBKGB2L'}).valid,true);
 assert.equal(validateEpcPaymentData({...base,iban:'GI75NWBK000000007099453'}).code,'bic-required');
});

test('IBAN format, country eligibility, MOD-97 and conditional BIC rules are checked',()=>{
 assert.equal(validateEpcIban('DE89370400440532013000').valid,true);
 assert.equal(validateEpcIban('DE89370400440532013001').code,'invalid-iban-checksum');
 assert.equal(validateEpcIban('TR330006100519786457841326').code,'ineligible-destination');
 assert.equal(validateEpcIban('DE8937040044053201300').code,'invalid-iban-length');
 assert.equal(validateEpcPaymentData({...base,iban:'GB82WEST12345698765432'}).code,'bic-required');
 assert.equal(validateEpcPaymentData({...base,iban:'GB82WEST12345698765432',bic:'NWBKGB2L'}).valid,true);
 assert.equal(validateEpcPaymentData({...base,bic:'NOT-A-BIC'}).code,'invalid-bic');
});

test('beneficiary, currency, amount and input limits fail closed without truncation',()=>{
 assert.equal(validateEpcPaymentData({...base,beneficiary:''}).code,'missing-beneficiary');
 assert.equal(validateEpcPaymentData({...base,beneficiary:'x'.repeat(71)}).code,'beneficiary-too-long');
 assert.equal(validateEpcPaymentData({...base,currency:'SEK'}).code,'unsupported-currency');
 assert.equal(validateEpcPaymentData({...base,amount:'0'}).code,'zero-amount');
 assert.equal(validateEpcPaymentData({...base,amount:'-1'}).code,'invalid-amount');
 assert.equal(validateEpcPaymentData({...base,amount:'1000000000.00'}).code,'amount-out-of-range');
 assert.equal(validateEpcPaymentData({...base,paymentReferenceScheme:'seOcr'}).code,'bankgirot-incompatible');
 assert.equal(validateEpcPaymentData({...base,unstructuredMessage:'x'.repeat(141)}).code,'sepa-payment-message-too-long');
 assert.equal(validateEpcPaymentData({...base,unstructuredMessage:'line 1\nline 2'}).code,'invalid-character');
});

test('UTF-8 byte limit is enforced independently from character counts',()=>{
 const exact=buildEpcPaymentPayload({...base,beneficiary:'A'.repeat(70),unstructuredMessage:'x'.repeat(140),beneficiaryInfo:'z'.repeat(70)});
 assert.equal(exact.byteLength,EPC_QR_MAX_BYTES);
 const multibyte={...base,beneficiary:'Å'.repeat(70),unstructuredMessage:'x'.repeat(140),beneficiaryInfo:'z'.repeat(70)};
 assert.equal(validateEpcPaymentData(multibyte).code,'payload-too-long');
 assert.equal(encodeEpcQr(exact.bytes).version,EPC_QR_MAX_VERSION);
});

test('local QR symbol uses M error correction, version cap and four-module quiet zone',()=>{
 const payload=buildEpcPaymentPayload({...base,beneficiary:'François D\'Alsace S.A.',unstructuredMessage:'Invoice INV-4'}).payload;
 const qr=encodeEpcQr(payload);assert.equal(qr.errorCorrection,'M');assert.equal(qr.errorCorrectionOrdinal,1);assert.ok(qr.version<=EPC_QR_MAX_VERSION);assert.equal(qr.size,qr.version*4+17);assert.equal(qr.quietZone,4);assert.equal(qr.modules.length,qr.size);assert.ok(qr.modules.every(row=>row.length===qr.size&&row.every(value=>typeof value==='boolean')));
 assert.equal(EPC_QR_MAX_BYTES,331);
});

test('all plans default EPC QR off, allow field visibility, and preserve issued snapshots',()=>{
 for(const plan of ['simple','advanced','entrepreneur']){const ws=createWorkspace(`${plan} workspace`,plan),doc=makeDocument(ws,'invoice');assert.equal(DOCUMENT_FIELD_DEFAULTS.epcQr,false);assert.equal(doc.visibilityDefaultsSnapshot.epcQr,false);doc.fieldVisibility.epcQr=true;assert.equal(effectiveDocumentFieldVisibility(doc,ws).epcQr,true);doc.status='sent';doc.visibilitySnapshot=effectiveDocumentFieldVisibility(doc,ws);ws.settings.documentFieldVisibility.epcQr=false;assert.equal(effectiveDocumentFieldVisibility(doc,ws).epcQr,true)}
});

test('SEPA message and EPC visibility survive encrypted backup restore without storing a QR image',async()=>{
 const ws=createWorkspace('SEPA workspace','advanced'),doc=makeDocument(ws,'invoice');ws.settings.documentFieldVisibility.epcQr=true;doc.visibilityDefaultsSnapshot={...doc.visibilityDefaultsSnapshot,epcQr:true};doc.sepaPaymentMessage='Invoice INV-2026-7';doc.fieldVisibility={epcQr:true};ws.documents.push(doc);
 const restored=await decryptBackup(await encryptBackup(ws,'strong-test-password'),'strong-test-password');
 assert.equal(restored.documents[0].sepaPaymentMessage,'Invoice INV-2026-7');assert.equal(restored.documents[0].fieldVisibility.epcQr,true);assert.equal(restored.settings.documentFieldVisibility.epcQr,true);assert.equal(Object.hasOwn(restored.documents[0],'qrImage'),false);
 const imported=sanitizeImportedWorkspace(restored);assert.equal(imported.documents[0].sepaPaymentMessage,'Invoice INV-2026-7');assert.equal(imported.settings.documentFieldVisibility.epcQr,true);
});
