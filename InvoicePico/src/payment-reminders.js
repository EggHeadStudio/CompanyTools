import {calculateInvoiceFinancialSummary,isValidCalendarDate,uid,cleanText} from './model.js';

export function resolvePaymentReminderEligibility(workspace,invoiceId,asOf){
 const invoice=workspace?.documents?.find(doc=>doc.id===invoiceId),summary=invoice&&calculateInvoiceFinancialSummary(invoice,workspace.paymentLedger||[],workspace.creditAllocations||[],workspace.documents||[],workspace.id,asOf);
 let reason='';
 if(!invoice||invoice.kind!=='invoice')reason='unsupported-document';
 else if(invoice.status!=='sent')reason='invoice-not-issued';
 else if(invoice.legacyPaymentStatus)reason='legacy-payment-review-required';
 else if(!isValidCalendarDate(invoice.dueDate))reason='invalid-due-date';
 else if(invoice.dueDate>=asOf)reason='not-overdue';
 else if(summary?.integrityError)reason='financial-integrity-error';
 else if(!Number.isSafeInteger(summary?.outstandingMinorUnits)||summary.outstandingMinorUnits<=0)reason='no-outstanding-balance';
 else if(invoice.status==='cancelled')reason='invoice-cancelled';
 return {eligible:!reason,reason,invoice,summary};
}

export function makePaymentReminderSnapshot(workspace,invoice,summary,input={}){
 if(!invoice||invoice.kind!=='invoice'||invoice.status!=='sent'||summary?.integrityError||!Number.isSafeInteger(summary?.outstandingMinorUnits)||summary.outstandingMinorUnits<=0)throw Object.assign(new Error('No eligible outstanding invoice balance.'),{code:'reminder-ineligible'});
 const id=cleanText(input.id,120)||`reminder-${uid()}`,seller=invoice.sellerSnapshot||workspace.org||{};
 return {id,operationId:cleanText(input.operationId,120)||id,workspaceId:workspace.id,sourceInvoiceId:invoice.id,sourceInvoiceNumber:String(invoice.number||''),sequence:1,reminderDate:input.reminderDate,createdAt:input.createdAt||new Date().toISOString(),originalInvoiceDate:String(invoice.issueDate||''),originalDueDate:invoice.dueDate,documentLanguage:input.documentLanguage||invoice.documentLanguage||workspace.settings?.defaultDocumentLanguage||'en',formattingLocale:workspace.settings?.locale||'en-GB',currency:invoice.currency,customerSnapshot:structuredClone(invoice.client||{}),sellerSnapshot:structuredClone(seller),originalInvoiceTotalMinorUnits:summary.totalMinorUnits,paidMinorUnits:summary.paidMinorUnits,appliedCreditMinorUnits:summary.creditAppliedMinorUnits,outstandingMinorUnits:summary.outstandingMinorUnits,paymentReferenceSnapshot:structuredClone(invoice.paymentReference||{}),paymentDestinationSnapshot:{bank:seller.bank||'',bankgiro:seller.bankgiro||'',iban:seller.iban||'',bic:seller.bic||''},message:cleanText(input.message,2000),status:'prepared',manualSend:null,snapshotVersion:1};
}

export function sanitizePaymentReminders(value=[],workspaceId='',documents=[]){
 const invoices=new Map((documents||[]).filter(doc=>doc?.kind==='invoice').map(doc=>[doc.id,doc])),seen=new Set(),out=[];
 for(const raw of Array.isArray(value)?value.slice(0,100000):[]){if(!raw||seen.has(raw.id)||!invoices.has(raw.sourceInvoiceId)||raw.workspaceId&&raw.workspaceId!==workspaceId||!Number.isSafeInteger(raw.outstandingMinorUnits)||raw.outstandingMinorUnits<=0||!isValidCalendarDate(raw.reminderDate)||!['prepared','sent','cancelled','superseded'].includes(raw.status))continue;const invoice=invoices.get(raw.sourceInvoiceId);if(invoice.currency!==raw.currency)continue;out.push({...raw,id:cleanText(raw.id,120),operationId:cleanText(raw.operationId,120),workspaceId,sourceInvoiceId:invoice.id,sourceInvoiceNumber:cleanText(raw.sourceInvoiceNumber,100),documentLanguage:cleanText(raw.documentLanguage,20)||'en',formattingLocale:cleanText(raw.formattingLocale,30)||'en-GB',message:cleanText(raw.message,2000),status:raw.status,customerSnapshot:raw.customerSnapshot&&typeof raw.customerSnapshot==='object'?raw.customerSnapshot:{},sellerSnapshot:raw.sellerSnapshot&&typeof raw.sellerSnapshot==='object'?raw.sellerSnapshot:{},paymentDestinationSnapshot:raw.paymentDestinationSnapshot&&typeof raw.paymentDestinationSnapshot==='object'?raw.paymentDestinationSnapshot:{},paymentReferenceSnapshot:raw.paymentReferenceSnapshot&&typeof raw.paymentReferenceSnapshot==='object'?raw.paymentReferenceSnapshot:{},manualSend:raw.manualSend&&typeof raw.manualSend==='object'?raw.manualSend:null,snapshotVersion:1});seen.add(raw.id)}return out;
}
