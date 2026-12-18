import {currencyMinorUnits} from './model.js';

// Presentation only. All financial states come from calculateInvoiceFinancialSummary.
export function invoiceStatusPresentation(invoice,summary){
  if(invoice.status==='draft')return {key:'Draft',tone:'draft',detailKey:''};
  if(invoice.status==='cancelled')return {key:'Cancelled',tone:'cancelled',detailKey:''};
  if(summary.integrityError)return {key:'Payment data needs review.',tone:'overdue',detailKey:''};
  const keys={paid:'Paid',settledByCredits:'Settled by credit',settledByPaymentsAndCredits:'Settled by payment and credit',partiallyPaid:'Partially paid',partiallyCovered:'Partially covered',partiallyCredited:'Partially credited',unpaid:'Unpaid'};
  const key=keys[summary.settlementStatus]||'Unpaid';
  if(summary.isOverdue)return {key:'Overdue',tone:'overdue',detailKey:key==='Unpaid'?'':key};
  return {key,tone:['paid','settledByCredits','settledByPaymentsAndCredits'].includes(summary.settlementStatus)?'paid':key==='Unpaid'?'draft':'sent',detailKey:''};
}

// Format an editable number, without a currency symbol or a lossy minor/100 conversion.
export function formatPaymentInputAmount(amountMinorUnits,currency,locale){
  if(!Number.isSafeInteger(amountMinorUnits))throw new Error('Payment amount is invalid.');
  const digits=currencyMinorUnits(currency),factor=10n**BigInt(digits),value=BigInt(amountMinorUnits),negative=value<0n,magnitude=negative?-value:value;
  const formatter=new Intl.NumberFormat(locale,{minimumFractionDigits:digits,maximumFractionDigits:digits});
  const parts=formatter.formatToParts(negative?-(magnitude/factor):magnitude/factor);
  const fraction=(magnitude%factor).toString().padStart(digits,'0');
  let result=parts.map(part=>part.type==='fraction'?fraction:part.type==='minusSign'?'-':part.value).join('');
  // The existing amount parser accepts an ASCII sign in every supported locale.
  if(negative&&magnitude/factor===0n)result='-'+result;
  return result;
}
