/* Small audited IndexedDB adapter: no cloud copies or usage-based storage bills. */
import {allocateUniquePaymentReference,sanitizePaymentReference,sanitizePaymentReferenceSequence,createInvoiceDraftFromQuote,transitionQuoteStatus,createInvoicePaymentEntry,createInvoicePaymentReversal,calculateInvoicePaymentSummary} from './model.js';
const DB_NAME='invoicepico-local-v1', VERSION=1, STORE='workspaces';
let dbPromise;
export function openDB(){
 if(dbPromise) return dbPromise;
 if(!('indexedDB' in window))return Promise.reject(new Error('IndexedDB unavailable. Use a modern browser over HTTPS or localhost.'));
 dbPromise=new Promise((resolve,reject)=>{
   const request=indexedDB.open(DB_NAME,VERSION);
   request.onupgradeneeded=()=>{const db=request.result;if(!db.objectStoreNames.contains(STORE))db.createObjectStore(STORE,{keyPath:'id'});};
   request.onsuccess=()=>{const db=request.result;db.onversionchange=()=>{db.close();dbPromise=null};resolve(db)};
   request.onerror=()=>{dbPromise=null;reject(request.error||new Error('Database failed to open'))};
   request.onblocked=()=>{dbPromise=null;reject(new Error('Please close other tabs of InvoicePico and try again.'))};
 });return dbPromise;
}
function operation(kind,mode,fn){return openDB().then(db=>new Promise((resolve,reject)=>{
 const tx=db.transaction(STORE,mode),request=fn(tx.objectStore(STORE));
 let result,requestError=null;
 request.onsuccess=()=>{result=request.result};request.onerror=()=>{requestError=request.error};
 tx.oncomplete=()=>resolve(result);tx.onerror=()=>reject(requestError||tx.error||new Error(`${kind} failed`));
 tx.onabort=()=>reject(tx.error||requestError||new Error('Storage operation was cancelled'));
}));}
export const listWorkspaces=()=>operation('List','readonly',s=>s.getAll());
export const readWorkspace=id=>operation('Read','readonly',s=>s.get(id));
export function writeWorkspace(workspace){return openDB().then(db=>new Promise((resolve,reject)=>{
 let tx,failure;const snapshot=structuredClone(workspace);
 try{tx=db.transaction(STORE,'readwrite');const store=tx.objectStore(STORE),request=store.get(snapshot.id);
  request.onsuccess=()=>{const current=request.result;snapshot.paymentReferenceSequence=Math.max(sanitizePaymentReferenceSequence(current?.paymentReferenceSequence),sanitizePaymentReferenceSequence(snapshot.paymentReferenceSequence));const latest=new Map([...(snapshot.paymentLedger||[]),...(current?.paymentLedger||[])].map(entry=>[entry.id,entry]));snapshot.paymentLedger=[...latest.values()];const put=store.put(snapshot);put.onerror=()=>{failure=put.error||new Error('Workspace save failed.');tx.abort()}};
  request.onerror=()=>{failure=request.error||new Error('Workspace save failed.');tx.abort()};tx.oncomplete=()=>resolve(snapshot.id);tx.onerror=()=>reject(failure||tx.error||new Error('Workspace save failed.'));tx.onabort=()=>reject(failure||tx.error||new Error('Workspace save was cancelled.'));
 }catch(error){reject(error)}
}))}
function paymentOperation(workspaceId,operationId,kind,mutate){return openDB().then(db=>new Promise((resolve,reject)=>{let tx,result,failure;try{tx=db.transaction(STORE,'readwrite');const store=tx.objectStore(STORE),request=store.get(workspaceId);request.onsuccess=()=>{const workspace=request.result;if(!workspace){failure=Object.assign(new Error('Workspace unavailable.'),{code:'workspace-unavailable'});tx.abort();return}workspace.paymentLedger=Array.isArray(workspace.paymentLedger)?workspace.paymentLedger:[];const previous=workspace.paymentLedger.find(entry=>entry.operationId===operationId);if(previous){try{result=mutate(workspace,{previous,idempotent:true});if(result.idempotent)return;failure=Object.assign(new Error('Payment operation identifier was already used with different details.'),{code:'idempotency-conflict'});tx.abort()}catch(error){failure=error;tx.abort()}return}try{result=mutate(workspace,{previous:null,idempotent:false});workspace.updatedAt=new Date().toISOString();store.put(workspace)}catch(error){failure=error;tx.abort()}};request.onerror=()=>{failure=request.error||new Error('Could not read the local workspace.');tx.abort()};tx.oncomplete=()=>resolve(result);tx.onerror=()=>reject(failure||tx.error||new Error('Payment operation failed.'));tx.onabort=()=>reject(failure||tx.error||new Error('Payment operation was cancelled.'))}catch(error){reject(error)}}))}
export function recordInvoicePayment(workspaceId,invoiceId,input){return paymentOperation(workspaceId,input.operationId,'payment',(workspace,{previous,idempotent})=>{const invoice=workspace.documents?.find(item=>item.id===invoiceId);if(!invoice)throw Object.assign(new Error('Invoice unavailable.'),{code:'invoice-unavailable'});if(previous){const same=previous.type==='payment'&&previous.invoiceId===invoiceId&&previous.amountMinorUnits===input.amountMinorUnits&&previous.currency===input.currency&&previous.paymentDate===input.paymentDate&&previous.method===input.method&&previous.transactionReference===(input.transactionReference||'')&&previous.note===(input.note||'');if(!same)throw Object.assign(new Error('Payment operation identifier was already used with different details.'),{code:'idempotency-conflict'});return {workspace,invoice,payment:previous,summary:calculateInvoicePaymentSummary(invoice,workspace.paymentLedger.filter(item=>item.invoiceId===invoiceId),workspaceId),idempotent:true}}const payment=createInvoicePaymentEntry(workspaceId,invoice,workspace.paymentLedger,input);workspace.paymentLedger.push(payment);return {workspace,invoice,payment,summary:calculateInvoicePaymentSummary(invoice,workspace.paymentLedger.filter(item=>item.invoiceId===invoiceId),workspaceId),idempotent:false}})}
export function reverseInvoicePayment(workspaceId,invoiceId,paymentId,reason,operationId){return paymentOperation(workspaceId,operationId,'reversal',(workspace,{previous})=>{const invoice=workspace.documents?.find(item=>item.id===invoiceId);if(!invoice)throw Object.assign(new Error('Invoice unavailable.'),{code:'invoice-unavailable'});if(previous){const same=previous.type==='reversal'&&previous.invoiceId===invoiceId&&previous.reversalOfPaymentId===paymentId&&previous.reason===reason;if(!same)throw Object.assign(new Error('Payment operation identifier was already used with different details.'),{code:'idempotency-conflict'});return {workspace,invoice,payment:previous,summary:calculateInvoicePaymentSummary(invoice,workspace.paymentLedger.filter(item=>item.invoiceId===invoiceId),workspaceId),idempotent:true}}const reversal=createInvoicePaymentReversal(workspaceId,invoice,workspace.paymentLedger,paymentId,reason,operationId);workspace.paymentLedger.push(reversal);return {workspace,invoice,payment:reversal,summary:calculateInvoicePaymentSummary(invoice,workspace.paymentLedger.filter(item=>item.invoiceId===invoiceId),workspaceId),idempotent:false}})}
export function reservePaymentReference(workspaceId,documentId,scheme){return openDB().then(db=>new Promise((resolve,reject)=>{
 let tx,result,failure;
 try{tx=db.transaction(STORE,'readwrite');const store=tx.objectStore(STORE),request=store.get(workspaceId);
  request.onsuccess=()=>{const workspace=request.result,doc=workspace?.documents?.find(item=>item.id===documentId);if(!doc){failure=Object.assign(new Error('Document unavailable.'),{code:'document-unavailable'});tx.abort();return}if(doc.status!=='draft'||doc.paymentReferenceFrozen){failure=Object.assign(new Error('A reference cannot be regenerated after the document is issued.'),{code:'reference-frozen'});tx.abort();return}
   try{const allocation=allocateUniquePaymentReference(workspace,doc,scheme);workspace.paymentReferenceSequence=allocation.sequence;doc.paymentReference=sanitizePaymentReference({scheme,value:allocation.value,unsupportedScheme:''});doc.updatedAt=new Date().toISOString();store.put(workspace);result={...allocation,paymentReference:structuredClone(doc.paymentReference),updatedAt:doc.updatedAt}}
   catch(error){failure=error;tx.abort()}
  };
  request.onerror=()=>{failure=request.error||new Error('Could not read the local workspace.');tx.abort()};
  tx.oncomplete=()=>resolve(result);tx.onerror=()=>reject(failure||tx.error||new Error('Could not reserve a unique payment reference.'));tx.onabort=()=>reject(failure||tx.error||new Error('Payment-reference reservation was cancelled.'));
 }catch(error){reject(error)}
}))}
export function convertQuoteToInvoice(workspaceId,quoteId){return openDB().then(db=>new Promise((resolve,reject)=>{
 let tx,result,failure;
 try{tx=db.transaction(STORE,'readwrite');const store=tx.objectStore(STORE),request=store.get(workspaceId);
  request.onsuccess=()=>{const workspace=request.result,quote=workspace?.documents?.find(item=>item.id===quoteId&&item.kind==='quote');if(!quote){failure=Object.assign(new Error('Quote unavailable.'),{code:'quote-unavailable'});tx.abort();return}
   const linked=(quote.convertedInvoiceIds||[]).map(id=>workspace.documents.find(item=>item.id===id&&item.kind==='invoice')).find(Boolean)||workspace.documents.find(item=>item.kind==='invoice'&&item.sourceQuoteId===quote.id);
   if(linked){quote.convertedInvoiceIds=[...new Set([...(quote.convertedInvoiceIds||[]),linked.id])].slice(-100);if(quote.status!=='converted'){try{transitionQuoteStatus(quote,'converted')}catch{failure=Object.assign(new Error('The quote and its linked invoice have inconsistent statuses. Review the local backup before continuing.'),{code:'conversion-state-mismatch'});tx.abort();return}}store.put(workspace);result={workspace,invoice:linked,alreadyConverted:true};return}
   if(quote.status==='converted'){failure=Object.assign(new Error('The linked invoice is no longer available. Restore it from a backup before converting again.'),{code:'converted-invoice-missing'});tx.abort();return}
   try{const invoice=createInvoiceDraftFromQuote(workspace,quote);transitionQuoteStatus(quote,'converted');quote.convertedInvoiceIds=[...new Set([...(quote.convertedInvoiceIds||[]),invoice.id])].slice(-100);workspace.documents.unshift(invoice);workspace.updatedAt=new Date().toISOString();store.put(workspace);result={workspace,invoice,alreadyConverted:false}}
   catch(error){failure=error;tx.abort()}
  };
  request.onerror=()=>{failure=request.error||new Error('Could not read the local workspace.');tx.abort()};
  tx.oncomplete=()=>resolve(result);tx.onerror=()=>reject(failure||tx.error||new Error('Quote conversion failed.'));tx.onabort=()=>reject(failure||tx.error||new Error('Quote conversion was cancelled.'));
 }catch(error){reject(error)}
}))}
export const deleteWorkspace=id=>operation('Delete','readwrite',s=>s.delete(id));
export const isStorageSupported=()=>!!window.indexedDB;
export async function estimateStorage(){
 if(!navigator.storage?.estimate)return null;
 const e=await navigator.storage.estimate();return {usage:e.usage||0,quota:e.quota||0};
}
export async function requestPersistentStorage(){return navigator.storage?.persist?await navigator.storage.persist():false;}
