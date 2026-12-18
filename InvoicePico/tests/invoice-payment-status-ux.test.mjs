import test from 'node:test';
import assert from 'node:assert/strict';
import {invoiceStatusPresentation,formatPaymentInputAmount} from '../src/invoice-payment-ui.js';
import {calculateInvoiceFinancialSummary,parseCurrencyMinorUnits,CURRENCIES,createInvoicePaymentEntry,emptyClient} from '../src/model.js';
import {LANGUAGES,documentLocale,t,hasTranslation} from '../src/i18n.js';
import {paymentStatusFixture,STATUS_CASES} from './invoice_payment_status_fixture.mjs';
const summary=w=>calculateInvoiceFinancialSummary(w.documents[0],w.paymentLedger,w.creditAllocations,w.documents,w.id,'2026-12-18');
for(const [state,key] of Object.entries(STATUS_CASES))test(`invoice header uses authoritative ${state} state without mutating records`,()=>{
 const w=paymentStatusFixture('simple',state),before=structuredClone(w),resolved=summary(w),presentation=invoiceStatusPresentation(w.documents[0],resolved);
 assert.equal(presentation.key,key);assert.deepEqual(w,before);
 if(state==='overduePartial')assert.equal(presentation.detailKey,'Partially paid');
 if(['draft','cancelled','paid','credit','mixed'].includes(state))assert.equal(resolved.isOverdue,false);
});
test('payment input formatting round-trips exact safe integer minor units for every currency and interface locale',()=>{
 for(const {code} of LANGUAGES)for(const currency of CURRENCIES)for(const value of [0,1,-1,100050,Number.MAX_SAFE_INTEGER]){
  const text=formatPaymentInputAmount(value,currency,documentLocale(code));let parsed;try{parsed=parseCurrencyMinorUnits(text,currency,documentLocale(code))}catch(error){assert.fail(`${code}/${currency}/${value}: ${text}: ${error.message}`)}assert.equal(parsed,value,`${code}/${currency}/${value}: ${text}`);
 }
 assert.match(formatPaymentInputAmount(100050,'EUR','fi-FI'),/^1[\s\u00a0]000,50$/u);
 assert.equal(formatPaymentInputAmount(100050,'EUR','en-GB'),'1,000.50');assert.equal(formatPaymentInputAmount(1000,'JPY','fi-FI').replace(/\s/gu,''),'1000');
 assert.throws(()=>formatPaymentInputAmount(1.1,'EUR','fi-FI'));
});
test('all displayed financial states and zero-balance explanation have actual entries in all 23 catalogs',()=>{
 const keys=[...new Set(Object.values(STATUS_CASES)),'There is no outstanding balance to record a payment.'];
 for(const {code} of LANGUAGES)for(const key of keys){assert.ok(hasTranslation(key,code),`${code}: ${key}`);assert.ok(t(key,code).trim())}
 assert.equal(t('Use the invoice currency','lt'),'Naudokite sąskaitos valiutą');assert.equal(t('Use the invoice currency','lv'),'Izmantojiet rēķina valūtu');
});
test('prefilling and display never bypass existing zero, negative, excessive or non-integer payment validation',()=>{
 const w=paymentStatusFixture(),invoice=w.documents[0],before=structuredClone(w);
 for(const amountMinorUnits of [0,-1,100051,1.1,NaN])assert.throws(()=>createInvoicePaymentEntry(w.id,invoice,w.paymentLedger,{id:'invalid',operationId:'invalid',amountMinorUnits,currency:'EUR',paymentDate:'2026-12-18',method:'bankTransfer'}));
 assert.deepEqual(w,before);
});
test('customer identity and invoice allocation are distinct from an optional bank transaction reference',()=>{
 const w=paymentStatusFixture(),d=w.documents[0];assert.equal(d.clientId,'internal-customer-id');assert.equal(d.number,'INV-UX-0001');assert.ok(d.paymentReference.value);assert.equal(Object.hasOwn(emptyClient(),'customerNumber'),false);
 const entry=createInvoicePaymentEntry(w.id,d,[],{id:'payment',operationId:'payment',amountMinorUnits:25000,currency:'EUR',paymentDate:'2026-12-18',method:'bankTransfer'});
 assert.equal(entry.transactionReference,'');assert.equal(entry.invoiceId,d.id);assert.equal(entry.workspaceId,w.id);
});
