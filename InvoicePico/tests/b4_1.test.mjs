import {test} from 'node:test';
import assert from 'node:assert/strict';
import {calculateDocument,createInvoiceDraftFromQuote,createWorkspace,makeDocument,PLANS,quoteLifecycleStatus,transitionQuoteStatus,sanitizeImportedWorkspace,today,futureDate,RECEIPT_PAYMENT_METHODS} from '../src/model.js';
import {LANGUAGES,t,TRANSLATION_KEY_COUNTS,MISSING_TRANSLATION_KEYS} from '../src/i18n.js';
import {B4_1_KEYS,B4_1_TRANSLATIONS} from '../src/i18n-b4-1.js';
import {encryptBackup,decryptBackup} from '../src/backup.js';

function quoteFixture(plan='simple'){
 const workspace=createWorkspace('B41 Studio',plan);workspace.org.name='B41 Studio';
 const quote=makeDocument(workspace,'quote');quote.client={...quote.client,name:'Lumen Client',email:'client@example.test'};quote.lines=[{id:'quote-line',description:'Design work',quantity:3,unit:'hours',price:85,taxRate:24,discount:5}];quote.discountType='fixed';quote.discountValue=10;quote.shipping=4;quote.paymentReference={scheme:'fiDomestic',value:'123456789012',unsupportedScheme:''};
 return {workspace,quote};
}

test('Simple, Advanced and Entrepreneur support quote creation',()=>{
 for(const plan of ['simple','advanced','entrepreneur']){assert.ok(PLANS[plan].features.includes('quote'));const doc=makeDocument(createWorkspace('Plan Ltd',plan),'quote');assert.equal(doc.status,'draft');assert.match(doc.validUntil,/^\d{4}-\d{2}-\d{2}$/);assert.equal(doc.quoteStatusHistory[0].status,'draft')}
});

test('quote lifecycle requires valid dates and records manual, local transitions',()=>{
 const {quote}=quoteFixture();assert.throws(()=>transitionQuoteStatus(quote,'accepted'),/status cannot/);assert.throws(()=>transitionQuoteStatus({...quote,validUntil:'2026-02-31'},'sent'),/real calendar date/);
 const at=`${today()}T12:00:00.000Z`;transitionQuoteStatus(quote,'sent',at);assert.equal(quote.status,'sent');assert.equal(quote.quoteStatusHistory.at(-1).source,'user-declared');transitionQuoteStatus(quote,'accepted',at);assert.equal(quote.status,'accepted');assert.equal(quote.quoteStatusHistory.at(-1).localDate,today());assert.throws(()=>transitionQuoteStatus(quote,'declined',at),/cannot be changed/);
});

test('quote expiry is derived without mutating its saved sent status',()=>{
 const {quote}=quoteFixture();quote.issueDate='2020-01-01';quote.validUntil='2020-01-31';quote.status='sent';assert.equal(quoteLifecycleStatus(quote,'2020-01-31'),'sent');assert.equal(quoteLifecycleStatus(quote,'2020-02-01'),'expired');assert.equal(quote.status,'sent');assert.throws(()=>transitionQuoteStatus(quote,'accepted','2020-02-01T10:00:00.000Z'),/Expired quotes/);
});

test('quote conversion creates a fresh invoice identity and payment state while preserving financial values',()=>{
 const {workspace,quote}=quoteFixture('entrepreneur'),at=`${today()}T12:00:00.000Z`;workspace.documents.push(quote);transitionQuoteStatus(quote,'sent',at);transitionQuoteStatus(quote,'accepted',at);const before=calculateDocument(quote),invoice=createInvoiceDraftFromQuote(workspace,quote);
 assert.equal(invoice.kind,'invoice');assert.equal(invoice.status,'draft');assert.notEqual(invoice.id,quote.id);assert.notEqual(invoice.number,quote.number);assert.equal(invoice.sourceQuoteId,quote.id);assert.equal(invoice.sourceQuoteNumber,quote.number);assert.equal(invoice.paymentReference.scheme,'none');assert.equal(invoice.paymentReference.value,'');assert.equal(invoice.paymentReferenceFrozen,false);assert.equal(invoice.paymentProfileCountry,'workspace');assert.equal(invoice.sepaRemittanceMode,'none');assert.equal(invoice.dueDate,futureDate(14));assert.equal(calculateDocument(invoice).total,before.total);assert.notEqual(invoice.lines[0].id,quote.lines[0].id);assert.equal(invoice.sourceQuoteRegulatoryProvenance.verificationStatus,'unverified');assert.equal(invoice.paymentMethod,undefined);
});

test('receipt payment fields are allow-listed and survive import sanitation',()=>{
 assert.deepEqual(RECEIPT_PAYMENT_METHODS,['notSpecified','bankTransfer','cash','card','mobile','other']);const workspace=createWorkspace('Receipt Ltd','simple'),receipt=makeDocument(workspace,'receipt');receipt.paymentMethod='bankTransfer';receipt.paymentMethodNote='TXN-123';workspace.documents.push(receipt);const restored=sanitizeImportedWorkspace(workspace).documents[0];assert.equal(restored.paymentMethod,'bankTransfer');assert.equal(restored.paymentMethodNote,'TXN-123');receipt.paymentMethod='invalid';workspace.documents[0]=receipt;assert.equal(sanitizeImportedWorkspace(workspace).documents[0].paymentMethod,'notSpecified');
});

test('encrypted backup round trip preserves quote lifecycle and both conversion links',async()=>{
 const {workspace,quote}=quoteFixture('entrepreneur'),at=`${today()}T12:00:00.000Z`;transitionQuoteStatus(quote,'sent',at);transitionQuoteStatus(quote,'accepted',at);
 const invoice=createInvoiceDraftFromQuote(workspace,quote);invoice.id='invoice-linked';invoice.sourceQuoteId=quote.id;invoice.sourceQuoteNumber=quote.number;quote.status='converted';quote.quoteStatusHistory.push({status:'converted',at,localDate:today(),source:'conversion'});quote.convertedInvoiceIds=['invoice-linked'];workspace.documents.push(quote,invoice);
 const restored=await decryptBackup(await encryptBackup(workspace,'B4.1 test passphrase'), 'B4.1 test passphrase');
 const restoredQuote=restored.documents.find(item=>item.id===quote.id),restoredInvoice=restored.documents.find(item=>item.id===invoice.id);
 assert.deepEqual(restoredQuote.convertedInvoiceIds,['invoice-linked']);assert.equal(restoredQuote.status,'converted');assert.equal(restoredQuote.quoteStatusHistory.at(-1).status,'converted');assert.equal(restoredInvoice.sourceQuoteId,quote.id);assert.equal(restoredInvoice.sourceQuoteNumber,quote.number);
});

test('B.4.1 UI catalog covers every new key in all 23 supported locales',()=>{
 assert.equal(Object.keys(B4_1_TRANSLATIONS).length,23);assert.equal(LANGUAGES.length,23);for(const locale of LANGUAGES){assert.equal(Object.keys(B4_1_TRANSLATIONS[locale.code]||{}).length,B4_1_KEYS.length,locale.code);assert.equal(TRANSLATION_KEY_COUNTS[locale.code],TRANSLATION_KEY_COUNTS.en,locale.code);if(locale.code!=='en')assert.equal(MISSING_TRANSLATION_KEYS[locale.code].length,0,locale.code);for(const key of B4_1_KEYS)assert.ok(t(key,locale.code).trim(),`${locale.code}: ${key}`)}
});
