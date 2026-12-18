import test from 'node:test';
import assert from 'node:assert/strict';
import {invoiceStatusPresentation,invoiceStatusSelection,invoiceMatchesPaymentFilter} from '../src/invoice-payment-ui.js';
import {calculateInvoiceFinancialSummary,workspaceInvoiceFinancialSummaries} from '../src/model.js';
import {LANGUAGES,hasTranslation} from '../src/i18n.js';
import {paymentStatusFixture,STATUS_CASES} from './invoice_payment_status_fixture.mjs';
const resolve=w=>calculateInvoiceFinancialSummary(w.documents[0],w.paymentLedger,w.creditAllocations,w.documents,w.id,'2026-12-18');
test('effective invoice states stay separate from the editable lifecycle without duplicate badges',()=>{
 for(const [state,key] of Object.entries(STATUS_CASES)){
  const w=paymentStatusFixture('simple',state),before=structuredClone(w),d=w.documents[0],summary=resolve(w),selection=invoiceStatusSelection(d,summary);
  assert.equal(selection.lifecycleValue,d.status);
  assert.deepEqual(selection.options.map(o=>o.value),['draft','sent','cancelled']);
  assert.ok(selection.options.every(o=>!o.disabled));
  assert.equal(selection.showEffectiveStatus,!['Draft','Sent','Cancelled'].includes(key));
  assert.equal(selection.value,({Draft:'draft',Sent:'sent',Cancelled:'cancelled',Paid:'paid',Overdue:'overdue'})[key]||summary.settlementStatus);
  assert.equal(invoiceStatusPresentation(d,summary).key,key);assert.deepEqual(w,before);
 }
});
test('cash paid, credit settled and mixed settlements are mutually exclusive filter categories',()=>{
 for(const [state,category] of [['paid','paid'],['credit','settledByCredits'],['mixed','settledByPaymentsAndCredits']]){
  const w=paymentStatusFixture('simple',state),d=w.documents[0],s=resolve(w);
  for(const filter of ['paid','unpaid','partial','overdue','settledByCredits','settledByPaymentsAndCredits'])assert.equal(invoiceMatchesPaymentFilter(d,s,filter),filter===category,`${state}/${filter}`);
 }
 for(const state of ['draft','cancelled']){const w=paymentStatusFixture('simple',state);for(const filter of ['unpaid','paid','partial','overdue'])assert.equal(invoiceMatchesPaymentFilter(w.documents[0],resolve(w),filter),false)}
 const w=paymentStatusFixture('simple','overduePartial');assert.equal(invoiceMatchesPaymentFilter(w.documents[0],resolve(w),'overdue'),true);assert.equal(invoiceMatchesPaymentFilter(w.documents[0],resolve(w),'partial'),true);
});
test('dashboard summaries include credit documents without introducing cash or outstanding balances',()=>{
 for(const [state,cash,credit] of [['credit',0,100050],['mixed',25000,75050]]){
  const w=paymentStatusFixture('simple',state),before=structuredClone(w),s=workspaceInvoiceFinancialSummaries(w.documents,w.paymentLedger,w.creditAllocations,w.id,'2026-12-18').get('invoice');
  assert.equal(s.paidMinorUnits,cash);assert.equal(s.creditAppliedMinorUnits,credit);assert.equal(s.outstandingMinorUnits,0);assert.equal(s.isOverdue,false);assert.deepEqual(w,before);
 }
});
test('every selectable lifecycle and effective badge is localized in all 23 catalogs',()=>{
 for(const state of Object.keys(STATUS_CASES)){const w=paymentStatusFixture('simple',state),summary=resolve(w),selection=invoiceStatusSelection(w.documents[0],summary),presentation=invoiceStatusPresentation(w.documents[0],summary);for(const {code} of LANGUAGES)for(const key of [...selection.options.map(o=>o.key),presentation.key,presentation.detailKey].filter(Boolean))assert.ok(hasTranslation(key,code),`${code}/${key}`)}
});
