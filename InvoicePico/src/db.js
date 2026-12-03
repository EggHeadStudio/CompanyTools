/* Small audited IndexedDB adapter: no cloud copies or usage-based storage bills. */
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
export const writeWorkspace=workspace=>operation('Write','readwrite',s=>s.put(structuredClone(workspace)));
export const deleteWorkspace=id=>operation('Delete','readwrite',s=>s.delete(id));
export const isStorageSupported=()=>!!window.indexedDB;
export async function estimateStorage(){
 if(!navigator.storage?.estimate)return null;
 const e=await navigator.storage.estimate();return {usage:e.usage||0,quota:e.quota||0};
}
export async function requestPersistentStorage(){return navigator.storage?.persist?await navigator.storage.persist():false;}
