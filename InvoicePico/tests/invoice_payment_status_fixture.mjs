import {createWorkspace,makeDocument,createInvoicePaymentEntry,createInvoicePaymentReversal,createCreditNoteFromInvoice} from '../src/model.js';
export const STATUS_CASES={unpaid:'Unpaid',paid:'Paid',partial:'Partially paid',overdue:'Overdue',overduePartial:'Overdue',draft:'Draft',cancelled:'Cancelled',credit:'Settled by credit',mixed:'Settled by payment and credit',reversed:'Unpaid',creditReversed:'Unpaid',partialCredit:'Partially credited',partialMixed:'Partially covered'};
export function paymentStatusFixture(plan='entrepreneur',state='unpaid',currency='EUR',instance=''){
 const w=createWorkspace('Payment UX synthetic workspace',plan,'en');w.id=`payment-ux-${plan}-${state}-${currency}${instance?'-'+instance:''}`;w.org.name='Payment UX Studio';w.org.iban='FI2112345600000785';w.org.currency=currency;w.settings.locale='en-GB';
 w.clients=[{id:'internal-customer-id',name:'Müller & Öst synthetic customer',email:'customer@example.test',country:'Germany'}];
 const d=makeDocument(w,'invoice');Object.assign(d,{id:'invoice',number:'INV-UX-0001',status:state==='draft'?'draft':state==='cancelled'?'cancelled':'sent',issueDate:'2026-01-01',dueDate:state.startsWith('overdue')||['draft','cancelled'].includes(state)?'2000-01-01':'2099-12-31',clientId:w.clients[0].id,client:structuredClone(w.clients[0]),currency,documentLanguage:'de',sellerSnapshot:structuredClone(w.org),lines:[{id:'line',description:'Synthetic payment UX service',quantity:1,price:currency==='JPY'?1000:1000.5,taxRate:0,discount:0}],paymentReference:{scheme:'fiDomestic',value:'559582243294671',unsupportedScheme:''},paymentReferenceFrozen:state!=='draft'});
 w.documents=[d];w.paymentLedger=[];w.creditAllocations=[];w.paymentReminders=[];w.recurringTemplates=[];
 const payment=(amount,id)=>createInvoicePaymentEntry(w.id,d,w.paymentLedger,{id,operationId:id+'-operation',amountMinorUnits:amount,currency,paymentDate:'2026-12-01',method:'bankTransfer'});
 if(['paid','reversed'].includes(state))w.paymentLedger.push(payment(100050,'payment-full'));
 if(['partial','overduePartial','mixed','partialMixed'].includes(state))w.paymentLedger.push(payment(25000,'payment-partial'));
 if(state==='reversed')w.paymentLedger.push(createInvoicePaymentReversal(w.id,d,w.paymentLedger,'payment-full','Synthetic reversal','payment-reversal'));
 if(['credit','mixed','creditReversed','partialCredit','partialMixed'].includes(state)){
  const note=createCreditNoteFromInvoice(w,d,[{sourceLineId:'line',quantity:1}],'Synthetic correction','create-credit');note.id='credit';note.number='CRN-UX-0001';note.status='sent';note.creditNoteSnapshot=structuredClone(note);w.documents.push(note);
  const amount=state==='mixed'?75050:['partialCredit','partialMixed'].includes(state)?25000:100050;
  w.creditAllocations.push({id:'allocation',operationId:'allocation-op',workspaceId:w.id,invoiceId:d.id,creditNoteId:note.id,type:'allocation',amountMinorUnits:amount,currency,allocationDate:'2026-12-01',createdAt:'2026-12-01T12:00:00.000Z',source:'user-recorded'});
  if(state==='creditReversed')w.creditAllocations.push({id:'allocation-reversal',operationId:'allocation-reversal-op',workspaceId:w.id,invoiceId:d.id,creditNoteId:note.id,type:'reversal',amountMinorUnits:0,reversalOfAllocationId:'allocation',reversalAmountMinorUnits:amount,currency,allocationDate:'2026-12-02',createdAt:'2026-12-02T12:00:00.000Z',source:'user-recorded'});
 }
 return JSON.parse(JSON.stringify(w));
}
