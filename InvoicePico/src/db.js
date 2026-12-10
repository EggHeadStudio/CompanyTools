/* Small audited IndexedDB adapter: no cloud copies or usage-based storage bills. */
import {allocateUniquePaymentReference,sanitizePaymentReference,sanitizePaymentReferenceSequence} from './model.js';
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
  request.onsuccess=()=>{snapshot.paymentReferenceSequence=Math.max(sanitizePaymentReferenceSequence(request.result?.paymentReferenceSequence),sanitizePaymentReferenceSequence(snapshot.paymentReferenceSequence));const put=store.put(snapshot);put.onerror=()=>{failure=put.error||new Error('Workspace save failed.');tx.abort()}};
  request.onerror=()=>{failure=request.error||new Error('Workspace save failed.');tx.abort()};tx.oncomplete=()=>resolve(snapshot.id);tx.onerror=()=>reject(failure||tx.error||new Error('Workspace save failed.'));tx.onabort=()=>reject(failure||tx.error||new Error('Workspace save was cancelled.'));
 }catch(error){reject(error)}
}))}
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
export const deleteWorkspace=id=>operation('Delete','readwrite',s=>s.delete(id));
export const isStorageSupported=()=>!!window.indexedDB;
export async function estimateStorage(){
 if(!navigator.storage?.estimate)return null;
 const e=await navigator.storage.estimate();return {usage:e.usage||0,quota:e.quota||0};
}
export async function requestPersistentStorage(){return navigator.storage?.persist?await navigator.storage.persist():false;}
